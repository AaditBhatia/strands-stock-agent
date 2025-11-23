#!/usr/bin/env node
import { App } from "aws-cdk-lib";
import { AgentFargateStack } from "../lib/agent-fargate-stack";

const app = new App();

new AgentFargateStack(app, "AgentFargateStack", {});