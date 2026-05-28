# Talking Points — Agentic Commerce on AWS

## Common Customer Objections and Responses

### "This feels too early / not mature enough"

**Response:** The infrastructure is live today. Perplexity Shopping handles real purchases. Amazon Rufus answers millions of queries daily. Shopify launched agent-ready APIs in Q1 2025. Adobe measured 4,700% growth in agent traffic to retail sites. The question is not whether this will happen — it is whether you will be ready when it does. Companies that build agent-compatible infrastructure now will have a 12-18 month head start.

### "Our customers want to talk to humans, not bots"

**Response:** Agentic commerce is not replacing human interaction — it is eliminating the tedious parts. Customers still make final decisions. The agent handles the 45 minutes of browsing, comparing, and checking stock. Think of it as removing friction, not removing humans. Data shows 73% of consumers already trust AI recommendations for routine purchases (McKinsey 2024).

### "We are worried about liability — what if the agent makes a wrong purchase?"

**Response:** This is a guardrails problem, not a technology problem. AWS Bedrock Guardrails lets you define hard limits: maximum spend, approved vendors, required human approval above thresholds. The agent operates within boundaries you control. It is similar to giving an employee a corporate card with spending limits — delegated authority with controls.

### "We already have a recommendation engine / chatbot"

**Response:** Recommendations suggest. Chatbots answer questions. Agents act. The difference is completion of the entire task. Your recommendation engine might show 10 products — an agent finds the best one, applies a coupon, and completes checkout. We are talking about a 10x reduction in purchase friction. Companies that moved from chatbots to agents saw 3-5x conversion improvement in early pilots.

### "What about security? Agents accessing payment info scares us"

**Response:** Legitimate concern. AWS addresses this with: IAM for fine-grained permissions, Cognito for delegated auth with scoped tokens, KMS for encrypting payment credentials, and CloudTrail for full audit trails. The agent never sees raw card numbers — it uses tokenized payment methods. This is actually more secure than a human customer service agent who can see full card details.

### "Can this work with our existing commerce platform (Shopify/Magento/SAP)?"

**Response:** Yes. The Lambda-based approach connects to any commerce platform via APIs. We have reference architectures for Shopify, WooCommerce, Magento, SAP Commerce Cloud, and Salesforce Commerce Cloud. You do not need to rip and replace — you add an agent layer on top of your existing stack.

### "How is this different from what Google/Microsoft is offering?"

**Response:** See competitive positioning section below. Short answer: AWS has the broadest model selection (Bedrock), the most mature serverless execution (Lambda), and the only managed MCP hosting (AgentCore). Azure and GCP require you to commit to a single model and lack the commerce-specific infrastructure.

---

## Discovery Questions to Ask the Customer

### Understanding Their Current State

1. What does your current customer purchase journey look like, from discovery to checkout?
2. Where do customers drop off most frequently in the funnel?
3. What commerce platform are you running today? (Shopify, custom, SAP, etc.)
4. Do you have existing AI/ML workloads? What models or services are you using?
5. How do you currently handle product search and discovery?

### Understanding Their Pain Points

6. What percentage of support tickets are about order status, product comparison, or returns?
7. How much time do your B2B customers spend on routine reorders?
8. What is your cart abandonment rate, and what are the top reasons?
9. How do you handle personalization today? Is it rule-based or ML-driven?
10. What is the average time-to-purchase for your typical customer?

### Understanding Their Ambition

11. Have you seen competitors deploying AI shopping agents?
12. What would it mean for your business if purchase friction dropped by 50%?
13. Are you thinking about this for B2C, B2B, or both?
14. Do you want to build your own agent, or make your platform accessible to third-party agents (like Perplexity)?
15. What is your timeline — exploring for next year, or ready to start a POC this quarter?

### Technical Qualification

16. Do you have an API layer over your product catalog and inventory?
17. How do you handle authentication for third-party integrations today?
18. What is your current AWS footprint? Are you using Bedrock already?
19. Do you have a data science/ML team, or would you need managed solutions?
20. What compliance requirements do you have? (PCI-DSS, GDPR, SOC2)

---

## ROI Framing by Vertical

### Retail / Direct-to-Consumer

**Key metrics to improve:**
- Conversion rate: Agents reduce purchase friction by 60-80% (industry pilots)
- Average order value: Agents cross-sell based on full preference history (+15-25% AOV)
- Customer acquisition cost: Agent-compatible stores get free traffic from AI platforms
- Support cost: Agents handle 70% of pre-purchase and post-purchase queries

**Framing:** "If agents drive even 5% of your GMV within 18 months, what is that worth? For a $500M retailer, that is $25M in agent-mediated sales — with lower CAC and higher AOV."

### B2B Procurement

**Key metrics to improve:**
- Procurement cycle time: From 2-4 weeks to 2-4 hours for routine purchases
- Compliance rate: Agents enforce approved vendor lists and budget limits automatically
- Maverick spend: Eliminate off-contract purchasing (typically 20-30% of spend)
- Staff productivity: Free procurement teams for strategic work, not routine orders

**Framing:** "Gartner says 90% of B2B commerce will be agent-mediated by 2028. Your buyers will expect to send an agent to your platform. If your platform is not agent-ready, you lose the order to a competitor who is."

### Marketplace / Platform

**Key metrics to improve:**
- Seller GMV: Agent-accessible listings get more visibility and transactions
- Platform stickiness: Become the default agent destination for your category
- Transaction volume: Agents process orders 24/7 without fatigue
- New revenue streams: Charge for premium agent API access or priority listing

**Framing:** "Being agent-ready is the new SEO. When AI agents choose where to send purchases, they pick platforms with the best APIs, fastest responses, and richest product data. This is your chance to define the standard for your vertical."

### BNPL / Fintech

**Key metrics to improve:**
- Transaction volume: Agents create new purchase occasions that require financing
- Approval speed: Real-time agent-to-BNPL negotiation (milliseconds vs. minutes)
- Default rate: Agents can enforce spending limits and verify affordability
- Market share: First BNPL provider that agents trust becomes the default

**Framing:** "Agents will choose the payment method with the best API, fastest approval, and lowest friction. If your BNPL option takes 3 seconds to approve via API while your competitor takes 30, agents will always choose you."

---

## Competitive Positioning

### vs. Azure AI (Microsoft)

| Dimension | AWS | Azure |
|-----------|-----|-------|
| Model choice | 30+ models on Bedrock (Claude, Nova, Llama, Mistral) | Primarily GPT-4/GPT-4o, limited third-party |
| Agent framework | Bedrock Agents + AgentCore (managed MCP) | Azure AI Agent Service (preview) |
| Serverless execution | Lambda (mature, battle-tested) | Azure Functions (comparable) |
| Commerce integration | Lambda connectors for all major platforms | Dynamics 365 Copilot (locked to Microsoft ecosystem) |
| MCP support | Native in AgentCore | Limited, third-party only |
| Pricing | Pay-per-invocation, no idle cost | Similar, but model costs higher for GPT-4 |

**Key differentiator:** AWS gives you model freedom. Azure locks you into GPT. When the best model for commerce tasks changes (and it will), you want the flexibility to switch without rewriting your agent. Also, AgentCore's native MCP support means you are future-proof for the emerging standard.

### vs. GCP Vertex AI (Google)

| Dimension | AWS | GCP |
|-----------|-----|-----|
| Model choice | 30+ models | Gemini + limited third-party |
| Agent framework | Bedrock Agents (GA) | Vertex AI Agents (GA) |
| Commerce expertise | Amazon retail DNA, Shopify partnership | Google Shopping heritage but less API focus |
| Enterprise adoption | 80%+ of Fortune 500 on AWS | Smaller enterprise footprint |
| MCP support | Native in AgentCore | Community extensions only |
| Ecosystem | 200+ services, largest partner network | Strong in data/ML, weaker in commerce |

**Key differentiator:** AWS has the largest enterprise customer base — your existing auth, networking, compliance, and data infrastructure is already here. Building agentic commerce on AWS means zero migration friction. GCP would require moving or duplicating your entire commerce infrastructure.

### vs. Building In-House (No Cloud Agent Platform)

| Dimension | AWS Managed | In-House |
|-----------|-------------|----------|
| Time to market | 4-8 weeks for POC | 6-12 months minimum |
| Model hosting | Managed, auto-scaling | GPU procurement, MLOps overhead |
| Protocol support | MCP/ACP built-in | Must implement and maintain yourself |
| Security | IAM, encryption, compliance built-in | Build your own auth/audit framework |
| Cost at scale | Pay-per-use, no idle | Over-provision or under-serve |
| Maintenance | AWS manages updates | Your team maintains everything |

**Key differentiator:** Building in-house means you are an AI infrastructure company. Your core business is commerce — let AWS handle the infrastructure while you focus on the customer experience that differentiates you.
