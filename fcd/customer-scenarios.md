# Customer Scenarios — Agentic Commerce on AWS

## Scenario 1: Online Retailer — "Enable AI Shopping for Our Brand"

### Customer Profile
Mid-to-large DTC (direct-to-consumer) retailer, $200M-$2B in annual GMV. Running on Shopify Plus or custom platform. Has 50,000+ SKUs. Seeing AI agent traffic to their site growing monthly (per Adobe, 4,700% growth industry-wide in early 2025).

### Problem
- AI agents (Perplexity, ChatGPT, future Google agents) are sending traffic to their site but cannot complete purchases
- Product pages are designed for humans, not machines — agents struggle to extract structured data
- Competitors with agent-ready APIs are capturing agent-mediated purchases
- Customer support is overwhelmed with repetitive queries that agents could handle
- Cart abandonment is 72% because the checkout flow has too much friction for automated workflows

### AWS Solution

**Architecture:** Bedrock Agents + Lambda + Shopify Storefront API

1. **Agent-Ready API Layer** (API Gateway + Lambda): Expose product catalog, inventory, pricing, and checkout as clean REST/MCP endpoints that any AI agent can consume
2. **Bedrock Agent** (brand's own shopping assistant): Deploy a branded AI shopping agent on their website that handles the full purchase journey
3. **MCP Server** (on AgentCore): Publish commerce capabilities as MCP tools so third-party agents (Perplexity, ChatGPT) can interact with the store
4. **Guardrails**: Bedrock Guardrails to prevent agents from offering unauthorized discounts or accessing restricted inventory

**Key AWS Services:** Amazon Bedrock, Bedrock AgentCore, AWS Lambda, API Gateway, DynamoDB, CloudFront

### Expected Outcome
- 15-25% of online transactions agent-mediated within 12 months
- 40% reduction in pre-purchase support tickets
- 3x faster time-to-purchase for agent-assisted sessions
- New traffic source: agents from Perplexity, ChatGPT, and others directing purchases to their MCP-enabled store

### Demo to Show
- Live demo of a Bedrock Agent browsing the product catalog, asking clarifying questions, and completing a purchase via Shopify API
- Show MCP server discovery: how a third-party agent finds and uses the store's capabilities
- Dashboard showing agent traffic analytics

---

## Scenario 2: B2B Procurement — "Automate Routine Purchasing"

### Customer Profile
Large enterprise ($5B+ revenue) with complex procurement processes. Spends $500M+ annually on indirect materials (office supplies, MRO, IT equipment). Procurement team of 50+ people spending 60% of time on routine reorders. Using SAP Ariba or Coupa for procurement management.

### Problem
- Routine reorders (paper, toner, safety equipment) take 2-4 weeks due to approval workflows
- Procurement staff spend 80% of time on transactions under $10K that should be automatic
- Maverick spend (off-contract purchasing) is 25% of total — compliance is a constant battle
- Suppliers have different ordering interfaces — no standardization
- Cannot enforce best-price selection across approved vendors consistently

### AWS Solution

**Architecture:** Bedrock Agents + Step Functions + Lambda + SAP Integration

1. **Procurement Agent** (Bedrock Agent): Understands purchase requests in natural language ("We need 50 boxes of nitrile gloves, large, delivered to Building C by Thursday")
2. **Policy Engine** (Lambda + DynamoDB): Encodes procurement policies — approved vendors, budget limits, approval thresholds, contract terms
3. **Multi-Vendor Comparison** (Step Functions): Agent queries multiple approved suppliers simultaneously, compares price/availability/delivery
4. **Auto-Approval Workflow** (Step Functions + SNS): Orders under threshold are auto-approved; above threshold triggers approval notification
5. **SAP Integration** (Lambda + SAP API): Creates purchase orders in SAP, updates inventory records, reconciles invoices

**Key AWS Services:** Amazon Bedrock, AWS Step Functions, AWS Lambda, DynamoDB, Amazon SNS, API Gateway, AWS Secrets Manager

### Expected Outcome
- Procurement cycle time for routine orders: from 14 days to 4 hours
- 70% of routine purchases fully automated (no human touch)
- Maverick spend reduced from 25% to under 5%
- Procurement team redeployed to strategic vendor management and cost optimization
- Annual savings of $8-15M on a $500M spend (better price selection + reduced processing cost)

### Demo to Show
- Slack/Teams integration where an employee types "Order 20 monitors for the new hires, budget $500 each"
- Agent queries three approved vendors, compares pricing, selects best option
- Auto-approval for under-threshold amount, PO created in mock SAP system
- Show guardrails: agent rejects request for non-approved vendor, requests manager approval for over-budget item

---

## Scenario 3: Marketplace Platform — "Make Our Platform Agent-Ready"

### Customer Profile
Online marketplace with 100K+ sellers and $5B+ in GMV. Think: vertical-specific Amazon (B2B industrial, fashion, electronics). Seeing Perplexity and other AI agents attempting to access their platform. Wants to become the "default destination" for agent-mediated purchases in their vertical.

### Problem
- AI agents are scraping their site inefficiently — poor experience, inaccurate data
- No structured API for agents to search, compare, and purchase across sellers
- Competitors are launching agent-ready APIs — risk of losing agent traffic share
- Need to maintain marketplace economics (commissions, advertising) in an agent-mediated world
- Seller tools are human-designed — need to enable sellers to manage listings via agents too

### AWS Solution

**Architecture:** MCP-Native Platform + API Gateway + ECS + Bedrock

1. **Commerce MCP Server** (AgentCore): Full marketplace capabilities exposed as MCP tools — search, filter, compare, purchase, track, return
2. **Agent Traffic Gateway** (API Gateway + Lambda): Rate limiting, authentication, and monetization layer for agent API access
3. **Seller Agent Tools** (Bedrock Agents): Agents that help sellers manage inventory, pricing, and listings across the marketplace
4. **Agent Analytics** (Kinesis + OpenSearch): Track which agents are sending traffic, conversion rates, and revenue attribution
5. **Sponsored Agent Results** (Custom ML): Advertising system adapted for agent interactions — promoted products in agent search results

**Key AWS Services:** Bedrock AgentCore, Amazon ECS, API Gateway, Amazon Kinesis, Amazon OpenSearch, AWS Lambda, Amazon ElastiCache

### Expected Outcome
- First-mover advantage: become the agent-preferred marketplace in their vertical
- 30% of GMV agent-mediated within 24 months (based on Adobe's 4,700% agent traffic growth trajectory)
- New revenue stream: agent API access tiers ($0.01/query for basic, premium for priority)
- Seller retention: sellers stay because the platform drives agent traffic they cannot get elsewhere
- 5x faster integration for new sellers (agent-managed onboarding)

### Demo to Show
- External AI agent (simulated Perplexity-style) discovering the marketplace via MCP, searching products, completing purchase
- Agent analytics dashboard showing traffic sources, conversion by agent type
- Seller-facing agent managing a listing: "Update pricing to match competitor, minimum 15% margin"
- Monetization demo: showing how sponsored results work in agent queries

---

## Scenario 4: BNPL/Fintech — "Agent-Ready Payments"

### Customer Profile
Buy Now Pay Later provider or payment fintech ($10B+ in annual transaction volume). Seeing AI shopping agents emerge that need to make purchase decisions — including financing decisions. Wants to be the default payment/financing option when agents complete purchases.

### Problem
- AI agents are completing purchases but defaulting to the simplest payment method (credit card on file)
- No API for agents to discover, evaluate, and select BNPL options in real-time
- Agent-mediated purchases happen in milliseconds — current BNPL approval flow takes 30+ seconds
- Risk assessment models are designed for human applicants, not agent-initiated transactions
- Losing market share to competitors who make their payment option "agent-discoverable"

### AWS Solution

**Architecture:** MCP Payment Tools + Real-Time Decisioning + Bedrock

1. **Payment MCP Server** (AgentCore): Expose BNPL capabilities as MCP tools — check eligibility, get terms, initiate financing, confirm payment
2. **Real-Time Decisioning** (Lambda + SageMaker endpoint): Sub-100ms credit/eligibility decisions optimized for agent speed requirements
3. **Agent Authentication** (Cognito + custom auth): Delegated payment authority — user pre-authorizes agent to use BNPL up to defined limits
4. **Fraud Detection** (Bedrock + SageMaker): ML models trained to detect unusual agent-initiated transaction patterns
5. **Smart Terms Engine** (Lambda + DynamoDB): Dynamically adjust BNPL terms based on merchant, product category, user history — all via API for agent consumption

**Key AWS Services:** Bedrock AgentCore, AWS Lambda, Amazon SageMaker, Amazon Cognito, DynamoDB, Amazon Fraud Detector, AWS KMS

### Expected Outcome
- Become the default BNPL option for AI shopping agents (first-mover advantage)
- 50ms average decision time (vs. 30s industry average) — agents always choose the fastest provider
- 20% increase in transaction volume from agent-mediated purchases within 12 months
- Lower fraud rate: agent transactions are more predictable and traceable than human ones
- New merchant partnerships: retailers want BNPL providers that work with agents

### Demo to Show
- Shopping agent reaching checkout, discovering BNPL option via MCP, checking eligibility, presenting terms to user for approval — all in under 2 seconds
- Comparison: agent tries competitor BNPL (slow, requires redirect) vs. AWS-powered BNPL (instant API response)
- Fraud detection dashboard showing agent transaction patterns and anomaly detection
- Merchant integration: one-line MCP tool registration to make BNPL available to all agents

---

## Cross-Scenario Themes

### What all scenarios have in common:

1. **Speed matters**: Agents choose the fastest response. Milliseconds win.
2. **APIs are the new storefront**: If agents cannot access your capabilities programmatically, you do not exist in the agent economy.
3. **Protocols are the new SEO**: MCP-discoverable services get agent traffic; others do not.
4. **Guardrails are essential**: Every scenario requires defined limits on what agents can do.
5. **AWS provides the full stack**: No scenario requires a service outside AWS.

### Mapping scenarios to customer signals:

| Customer says... | Show them... |
|-----------------|--------------|
| "We want our own AI shopping assistant" | Scenario 1 |
| "Our procurement process is too slow" | Scenario 2 |
| "We need to make our platform AI-ready" | Scenario 3 |
| "Agents are not choosing our payment option" | Scenario 4 |
| "We do not know where to start" | Start with Scenario 1, simplest path |
