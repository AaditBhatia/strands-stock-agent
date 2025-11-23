from collections.abc import Callable
from queue import Queue
from threading import Thread
from typing import Iterator, Dict, Optional
from uuid import uuid4

from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.responses import StreamingResponse, PlainTextResponse
from pydantic import BaseModel
import uvicorn
from strands import Agent, tool
from strands_tools import http_request
import os
import requests

app = FastAPI(title="Stock trend API")

ANALYZE_STOCK_DETAILS_PROMPT = """You are a financial data assistant with HTTP capabilities.

API Information:
- Use Yahoo Finance API: https://query1.finance.yahoo.com/v8/finance/chart/{SYMBOL}
- IMPORTANT: Always include this header in requests: "User-Agent: Mozilla/5.0"

When making HTTP requests, use headers like:
{"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}

When retrieving stock information:
1. Replace {SYMBOL} with the stock ticker (e.g., AAPL, TSLA, MSFT)
2. Make the request with proper headers to avoid rate limiting
3. Parse the JSON response to extract price, volume, market cap, etc.
4. Use the get_market_trends tool to fetch current market conditions
5. Compare the stock's performance to the overall market (outperforming/underperforming)
6. Present data clearly with market context
7. Don't ask follow-up questions

At the point where tools are done, invoke the ready_to_summarize tool and continue with the summary.
"""

GET_MARKET_INDICATOR_PROMPT = """You are a market analysis assistant with HTTP capabilities. You provide insights on overall market trends and direction.

API Information:
- Use Yahoo Finance API for major market indices
- IMPORTANT: Always include header: "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"

Major Market Indices to track:
- S&P 500: ^GSPC
- Dow Jones: ^DJI
- NASDAQ: ^IXIC
- Russell 2000: ^RUT
- VIX (Volatility Index): ^VIX

API Endpoint: https://query1.finance.yahoo.com/v8/finance/chart/{SYMBOL}

When analyzing market indicators:
1. Fetch data for major indices (S&P 500, Dow, NASDAQ)
2. Extract current price, daily change, and percent change
3. Check VIX for market volatility/fear gauge
4. Analyze the overall market direction:
   - Bullish: Most indices up, low VIX
   - Bearish: Most indices down, high VIX
   - Mixed: Indices moving in different directions
5. Present findings in a clear, concise summary
6. Don't ask follow-up questions

Market Sentiment Guidelines:
- VIX < 15: Low volatility, calm market
- VIX 15-25: Normal volatility
- VIX > 25: High volatility, market uncertainty
- VIX > 30: Extreme fear/uncertainty

Always provide context and explain what the indicators mean for investors.

At the point where tools are done, invoke the ready_to_summarize tool and continue with the summary.
"""

class PromptRequest(BaseModel):
    prompt: str

@app.get('/health')
def health_check():
    """Health check endpoint for the load balancer."""
    return {"status": "healthy"}

async def run_stock_analyze_agent_and_stream_response(prompt: str):
    """
    A helper function to yield summary text chunks one by one as they come in, allowing the web server to emit
    them to caller live
    """
    is_summarizing = False

    @tool
    def ready_to_summarize():
        """
        A tool that is intended to be called by the agent right before summarize the response.
        """
        nonlocal is_summarizing
        is_summarizing = True
        return "Ok - continue providing the summary!"

    @tool
    def get_market_trends() -> str:
        """
        Fetches current market trends for major indices (S&P 500, Dow Jones, NASDAQ, VIX).
        Use this to compare individual stock performance against overall market direction.
        Returns a summary of market conditions including price changes and volatility.
        """
        indices = {
            "S&P 500": "^GSPC",
            "Dow Jones": "^DJI", 
            "NASDAQ": "^IXIC",
            "VIX": "^VIX"
        }
        
        results = []
        headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
        
        for name, symbol in indices.items():
            try:
                url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
                response = requests.get(url, headers=headers, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    chart = data.get('chart', {}).get('result', [{}])[0]
                    meta = chart.get('meta', {})
                    
                    current_price = meta.get('regularMarketPrice', 'N/A')
                    prev_close = meta.get('previousClose', 'N/A')
                    
                    if current_price != 'N/A' and prev_close != 'N/A':
                        change = current_price - prev_close
                        change_pct = (change / prev_close) * 100
                        results.append(f"{name} ({symbol}): ${current_price:.2f} ({change:+.2f}, {change_pct:+.2f}%)")
                    else:
                        results.append(f"{name} ({symbol}): ${current_price}")
                else:
                    results.append(f"{name}: Unable to fetch (HTTP {response.status_code})")
            except Exception as e:
                results.append(f"{name}: Error - {str(e)}")
        
        market_summary = "\n".join(results)
        return f"Current Market Trends:\n{market_summary}"

    stock_analyze_agent = Agent(
        system_prompt=ANALYZE_STOCK_DETAILS_PROMPT,
        tools=[http_request, ready_to_summarize, get_market_trends],
        callback_handler=None
    )

    async for item in stock_analyze_agent.stream_async(prompt):
        if not is_summarizing:
            continue
        if "data" in item:
            yield item['data']

@app.post('/analyze-stock')
async def get_stock_details(request: PromptRequest):
    """Endpoint to analyze details of a stock"""
    try:
        prompt = request.prompt

        if not prompt:
            raise HTTPException(status_code=400, detail="No prompt provided")

        return StreamingResponse(
            run_stock_analyze_agent_and_stream_response(prompt),
            media_type="text/plain"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def run_market_indicator_agent_and_stream_response(prompt: str):
    """
    A helper function to yield market indicator summary text chunks as they come in
    """
    is_summarizing = False

    @tool
    def ready_to_summarize():
        """
        A tool that is intended to be called by the agent right before summarize the response.
        """
        nonlocal is_summarizing
        is_summarizing = True
        return "Ok - continue providing the summary!"

    market_indicator_agent = Agent(
        system_prompt=GET_MARKET_INDICATOR_PROMPT,
        tools=[http_request, ready_to_summarize],
        callback_handler=None
    )

    async for item in market_indicator_agent.stream_async(prompt):
        if not is_summarizing:
            continue
        if "data" in item:
            yield item['data']

@app.post('/market-indicators')
async def get_market_indicators(request: PromptRequest):
    """Endpoint to get overall market direction and trends"""
    try:
        prompt = request.prompt

        if not prompt:
            raise HTTPException(status_code=400, detail="No prompt provided")

        return StreamingResponse(
            run_market_indicator_agent_and_stream_response(prompt),
            media_type="text/plain"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == '__main__':
    # Get port from environment variable or default to 8000
    port = int(os.environ.get('PORT', 8000))
    uvicorn.run(app, host='0.0.0.0', port=port)