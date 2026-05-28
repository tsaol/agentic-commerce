# Agentic Commerce on AWS — Deck Outline

## Slide 1: Title

**Title:** Agentic Commerce: The Next Frontier of AI-Powered Shopping

**Subtitle:** How autonomous AI agents are transforming the $30T global commerce market

**Visual:** Abstract illustration of an AI agent navigating between brands, payment, and delivery icons.

**Speaker Notes:**
Welcome everyone. Today we are going to talk about a major shift happening in commerce. We are moving from a world where AI assists humans in shopping to one where AI agents act on behalf of humans — browsing, comparing, negotiating, and purchasing autonomously. This is agentic commerce, and it represents the biggest change to online retail since the smartphone.

---

## Slide 2: Agenda

**Title:** What We Will Cover Today

**Bullets:**
- What is Agentic Commerce?
- Market opportunity and momentum
- The shift from "AI assists" to "AI acts"
- Key protocols and players
- AWS solution architecture
- Getting started together

**Visual:** Simple numbered list with icons for each section.

**Speaker Notes:**
Here is our agenda. We will start with what agentic commerce actually means, look at the market data showing why this matters now, then get into the technical architecture and how AWS enables it. We will finish with concrete next steps we can take together.

---

## Slide 3: What is Agentic Commerce? (Definition)

**Title:** Agentic Commerce Defined

**Bullets:**
- AI agents that autonomously discover, evaluate, negotiate, and purchase products on behalf of users
- Goes beyond chatbots and recommendations — agents take real action
- Agents operate with delegated authority within user-defined guardrails
- End-to-end: from intent to delivery tracking, handled by AI
- Not science fiction — live today with Perplexity Shopping, Amazon Rufus, Shopify Sidekick

**Visual:** Spectrum diagram: Search → Recommendation → Chatbot → Copilot → Autonomous Agent (highlight the last one)

**Speaker Notes:**
Let me define what we mean. Agentic commerce is when an AI agent does not just help you shop — it shops for you. The agent understands your preferences, finds products across multiple stores, compares prices, applies coupons, checks reviews, and completes the purchase. It operates within boundaries you set: budget limits, brand preferences, delivery requirements. Think of it as a personal shopper that never sleeps and has perfect memory.

---

## Slide 4: What is Agentic Commerce? (Visual Concept)

**Title:** The Agent Shopping Journey

**Bullets:**
- User: "I need running shoes under $150, neutral cushioning, arrives by Friday"
- Agent: Searches 12 retailers, filters 847 options to 5 finalists
- Agent: Checks real-time inventory, applies available coupons
- Agent: Presents top 3 with reasoning, user approves in one tap
- Agent: Completes purchase, tracks shipping, handles returns if needed

**Visual:** Flow diagram showing user intent → agent research → agent action → confirmation → fulfillment

**Speaker Notes:**
Here is what the experience looks like in practice. The user expresses an intent in natural language. The agent breaks this into sub-tasks, queries multiple sources, and does the heavy lifting. The user only needs to approve the final decision. This is not a chatbot asking clarifying questions — this is an agent doing real work and coming back with results.

---

## Slide 5: Market Opportunity (Size)

**Title:** A Trillion-Dollar Opportunity

**Bullets:**
- McKinsey: AI-powered commerce will generate $3-5 trillion in value by 2030
- Global e-commerce GMV projected at $8.1T by 2026 (eMarketer)
- Agent-mediated transactions expected to reach 15-25% of online commerce by 2028
- Adobe Analytics: AI agent traffic to retail sites grew 4,700% in early 2025
- First-mover advantage is significant — infrastructure choices made now will persist for a decade

**Visual:** Bar chart showing commerce value growth 2024-2030, with "agentic" portion growing exponentially.

**Speaker Notes:**
The numbers are staggering. McKinsey estimates AI-powered commerce will generate three to five trillion dollars in value by 2030. Adobe measured a 4,700% increase in AI agent traffic to retail sites in just the first months of 2025. We are at the very beginning of this curve, which means the architectural decisions companies make today will determine their position for years to come.

---

## Slide 6: Market Opportunity (Adoption Signals)

**Title:** The Market is Moving Fast

**Bullets:**
- Gartner: 90% of B2B commerce interactions will be agent-mediated by 2028
- Shopify: Launched agent-ready commerce APIs (Q1 2025)
- Perplexity: "Buy with Pro" — one-click agent purchasing live today
- Amazon: Rufus AI agent handling millions of shopping queries daily
- PayPal: Agent Checkout for merchant-free AI payments
- MasterCard: Agent Pay protocol launched Feb 2025

**Visual:** Timeline showing key launches in 2024-2025 (Rufus, Perplexity Buy, Shopify APIs, PayPal Agent Checkout, MasterCard Agent Pay).

**Speaker Notes:**
This is not a future prediction — it is happening now. Gartner says 90% of B2B commerce will be agent-mediated by 2028. Every major player is making moves. Shopify launched agent-ready APIs. PayPal and MasterCard both released agent payment protocols. Perplexity already lets users buy products directly through an AI agent. The infrastructure race is on.

---

## Slide 7: The Shift — From "AI Assists" to "AI Acts"

**Title:** The Paradigm Shift

| Before (AI Assists) | After (AI Acts) |
|---------------------|-----------------|
| Customer searches manually | Agent searches autonomously |
| AI suggests products | Agent evaluates and selects |
| Human compares prices | Agent negotiates best terms |
| Manual checkout process | Agent completes transaction |
| Human tracks delivery | Agent manages post-purchase |
| Reactive customer service | Proactive issue resolution |

**Visual:** Two-column comparison with arrows showing the transformation.

**Speaker Notes:**
This slide captures the fundamental shift. In the old model, AI was a helper — it made suggestions, you did the work. In the new model, AI is an actor — it does the work, you approve the result. This changes everything about how commerce platforms need to be built. APIs need to be machine-readable. Authentication needs to support delegated authority. Payment needs to handle agent-to-agent transactions.

---

## Slide 8: Key Players and Protocols

**Title:** The Protocol Landscape

**Bullets:**
- **ACP (Agent Communication Protocol)** — BeeAI/IBM: agent-to-agent messaging standard
- **UCP (Unified Commerce Protocol)** — Shopify: standardized commerce API for agents
- **MCP (Model Context Protocol)** — Anthropic: tool integration standard (open source, 100K+ stars)
- **Agent Pay** — MasterCard/Visa: delegated payment authority for AI agents
- **OpenAPI + AI Plugins** — Foundation layer for tool discovery

**Visual:** Ecosystem map showing protocols connecting agents, merchants, and payment providers.

**Speaker Notes:**
The ecosystem is coalescing around several key protocols. MCP from Anthropic has become the de facto standard for how agents connect to tools — it has over 100,000 GitHub stars and broad adoption. Shopify launched UCP specifically for commerce. MasterCard and Visa are competing on the payment authorization side. The important point for your architecture: you want to support multiple protocols because the market has not consolidated yet.

---

## Slide 9: Protocol Deep Dive — Why This Matters

**Title:** Protocols Enable the Agent Economy

**Bullets:**
- Without standards: every agent-merchant pair needs custom integration (N x M problem)
- With protocols: build once, connect to any agent (N + M solution)
- MCP: 30+ major companies adopting (Shopify, Block, Replit, Sourcegraph)
- Key pattern: agents discover capabilities, negotiate access, execute actions
- AWS supports all major protocols through Bedrock and AgentCore

**Visual:** Diagram showing N x M integration mess vs. clean protocol-mediated architecture.

**Speaker Notes:**
Why do protocols matter? Without them, if you have 100 agents and 1,000 merchants, you need 100,000 custom integrations. With a standard protocol, you need 1,100 implementations — each side just implements the protocol once. This is the same pattern that made the web work (HTTP) and payments work (card networks). AWS gives you the flexibility to support all these protocols from day one.

---

## Slide 10: Three-Layer Architecture

**Title:** The Agentic Commerce Stack

**Layer 1 — Intelligence (Model Layer):**
- Foundation models (Claude, Nova) for reasoning and planning
- Fine-tuned models for domain expertise (pricing, inventory, negotiation)

**Layer 2 — Protocol (Communication Layer):**
- MCP for tool integration
- ACP/UCP for commerce-specific interactions
- OAuth/OIDC for delegated authentication

**Layer 3 — Execution (Action Layer):**
- API calls to merchants and payment providers
- Order management and fulfillment
- Monitoring, guardrails, and compliance

**Visual:** Three horizontal layers with AWS services mapped to each layer.

**Speaker Notes:**
Here is how we think about the architecture. Three layers. The intelligence layer is your foundation model — it reasons about what the user wants and plans how to get it. The protocol layer handles communication between the agent and external systems. The execution layer is where real actions happen — placing orders, processing payments, tracking shipments. AWS covers all three layers natively.

---

## Slide 11: Why AWS?

**Title:** AWS: The Complete Platform for Agentic Commerce

**Bullets:**
- **Amazon Bedrock**: Access to Claude, Nova, and 30+ models with built-in agent framework
- **Bedrock AgentCore**: Managed agent runtime with built-in MCP support
- **AWS Lambda**: Serverless execution for agent actions at any scale
- **Amazon ECS/EKS**: Container orchestration for complex agent workflows
- **Amazon EventBridge**: Event-driven agent triggers and coordination
- **AWS IAM + Cognito**: Enterprise-grade delegated authentication
- **Existing integrations**: 200+ AWS services your agents can use

**Visual:** AWS architecture diagram with services mapped to agentic commerce use cases.

**Speaker Notes:**
Why build on AWS? Because we have the complete stack. Bedrock gives you the best models with a managed agent framework. AgentCore provides MCP support out of the box. Lambda lets your agents execute actions without managing servers. IAM gives you the fine-grained permissions agents need to operate safely. And you get access to 200+ services — DynamoDB for state, SQS for queuing, Step Functions for orchestration. No other cloud gives you this breadth.

---

## Slide 12: AWS Solution — Bedrock Agents Approach

**Title:** Approach 1: Bedrock Agents (Fastest to Market)

**Bullets:**
- Fully managed agent framework — no infrastructure to manage
- Built-in support for action groups, knowledge bases, and guardrails
- Connect to commerce APIs via OpenAPI schema definitions
- Native Claude model access with multi-step reasoning
- Best for: rapid prototyping, standard commerce workflows, teams without ML expertise

**Architecture:**
User → Bedrock Agent → Action Groups (Product Search, Cart, Checkout) → Merchant APIs

**Visual:** Simple architecture diagram showing Bedrock Agent connecting to commerce action groups.

**Speaker Notes:**
The fastest path to production is Bedrock Agents. You define your commerce actions as action groups — product search, add to cart, checkout — provide OpenAPI schemas, and Bedrock handles the orchestration. The agent reasons about what to do, calls the right APIs, and manages the conversation. You can go from zero to a working agent in days, not months.

---

## Slide 13: AWS Solution — Lambda + Shopify/Platform Approach

**Title:** Approach 2: Lambda + Commerce Platform (Maximum Flexibility)

**Bullets:**
- Serverless agent actions via Lambda functions
- Direct integration with Shopify, WooCommerce, Magento APIs
- Step Functions for complex multi-step purchasing workflows
- DynamoDB for agent memory and user preference storage
- Best for: custom workflows, existing platform integrations, high-volume transactions

**Architecture:**
Agent → API Gateway → Lambda Functions → Shopify/Commerce APIs + DynamoDB + Step Functions

**Visual:** Event-driven architecture diagram with Lambda at the center.

**Speaker Notes:**
If you need maximum flexibility or already have a commerce platform like Shopify, this approach gives you full control. Lambda functions handle each agent action — search, compare, purchase. Step Functions orchestrate complex flows like multi-vendor orders. DynamoDB stores agent memory so it remembers user preferences across sessions. This is ideal when you need to customize every step of the experience.

---

## Slide 14: AWS Solution — MCP-Native Approach

**Title:** Approach 3: MCP-Native Agent (Future-Proof)

**Bullets:**
- Build agents that speak MCP natively — the emerging industry standard
- AgentCore provides managed MCP server hosting
- Agents discover merchant capabilities dynamically via MCP
- Supports multi-agent collaboration (shopping agent + payment agent + logistics agent)
- Best for: platform companies, marketplaces, those building for the agent economy

**Architecture:**
User Agent → MCP Protocol → Commerce MCP Server (on AgentCore) → Merchant Systems

**Visual:** Multi-agent diagram showing MCP connections between specialized agents.

**Speaker Notes:**
The most forward-looking approach uses MCP natively. Your commerce capabilities are exposed as MCP tools that any agent can discover and use. This means you are not just building for your own agent — you are making your commerce platform accessible to every AI agent in the ecosystem. If you are a marketplace or platform, this is how you stay relevant as agents become the primary shopping interface.

---

## Slide 15: Customer Benefits

**Title:** What You Get with AWS

**Bullets:**
- **Faster time-to-market**: Go from concept to production agent in 4-8 weeks (vs. 6-12 months DIY)
- **Lower cost**: Serverless pricing means you pay per agent action, not per server
- **Enterprise security**: IAM, encryption, compliance certifications (SOC2, PCI-DSS, HIPAA)
- **Scale without limits**: Handle Black Friday traffic spikes without pre-provisioning
- **Model flexibility**: Switch between Claude, Nova, or custom models without code changes
- **Future-proof**: Support emerging protocols (MCP, ACP, UCP) as standards evolve

**Visual:** Six benefit cards with icons and short descriptions.

**Speaker Notes:**
Let me summarize the business case. With AWS, you get to market in weeks, not months. You pay only for what you use — no idle servers waiting for agent requests. You get enterprise-grade security built in, which matters when agents are handling payments and personal data. And you stay future-proof because we support all the emerging standards. This is not a bet on one protocol — it is a platform that adapts as the market evolves.

---

## Slide 16: Getting Started Path

**Title:** Your Path to Agentic Commerce

**Step 1 — Discovery Workshop (1 day):**
- Identify highest-value agent use cases for your business
- Map current architecture to agentic patterns
- Define success metrics

**Step 2 — POC (4-6 weeks):**
- Build a working agent for your top use case
- Integrate with your existing commerce stack
- Measure performance against baselines

**Step 3 — Production (4-8 weeks after POC):**
- Harden security and add guardrails
- Scale testing and load verification
- Launch to customers with monitoring

**Visual:** Three-step roadmap with timeline.

**Speaker Notes:**
Here is how we work together. We start with a one-day workshop where we identify your highest-value use case and design the architecture. Then we build a POC in four to six weeks — a real, working agent connected to your systems. Once validated, we harden it for production in another four to eight weeks. Total time from idea to production: three to four months. We have SA resources available to support you through each phase.

---

## Slide 17: Call to Action

**Title:** Next Steps

**Bullets:**
- Schedule a one-day Agentic Commerce Discovery Workshop (free, on-site or virtual)
- Get access to AWS Agentic Commerce reference architectures and sample code
- Connect with our specialist SA team for your vertical
- Join the AWS Agentic Commerce early adopter program (priority support + credits)

**Contact:** [Your SA name and email]

**Visual:** Clean layout with clear CTA buttons and contact information.

**Speaker Notes:**
Here is what I recommend as next steps. We offer a free one-day workshop where we dig into your specific use cases and design an architecture together. We also have reference code and architectures you can start with today. And if you want to move fast, our early adopter program gives you priority SA support and AWS credits to fund your POC. What makes sense for your timeline?

---

## Slide 18: Q&A / Discussion

**Title:** Discussion

**Suggested questions to prompt if audience is quiet:**
- "Which part of your customer journey do you think agents could transform first?"
- "How are you thinking about the balance between agent autonomy and human oversight?"
- "What is your current commerce platform stack?"
- "Have you seen competitors making moves in this space?"

**Visual:** Simple "Questions?" with contact details.

**Speaker Notes:**
I would love to hear your thoughts. What resonated most? Where do you see the biggest opportunity — or the biggest risk — for your business? Let us have an open conversation about what this could look like for you specifically.
