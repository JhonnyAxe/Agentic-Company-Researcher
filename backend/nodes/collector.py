from langchain_core.messages import AIMessage

from ..classes import ResearchState


class Collector:
    """Collects and organizes all research data before curation."""

    async def collect(self, state: ResearchState) -> ResearchState:
        """Collect and verify all research data is present."""
        company = state.get('company', 'Unknown Company')
        job_id = state.get('job_id')
        msg = [f"📦 Collecting research data for {company}:"]

        # Map node outputs to top-level data keys (merge if present)
        node_to_field = {
            "company_analyst": ("company_data", "🏢 Company"),
            "industry_analyst": ("industry_data", "🏭 Industry"),
            "financial_analyst": ("financial_data", "💰 Financial"),
            "news_scanner": ("news_data", "📰 News"),
        }

        for node_key, (data_field, label) in node_to_field.items():
            data = state.get(data_field, {}) or {}
            if not data and (node_payload := state.get(node_key)):
                data = (
                    node_payload.get(data_field)
                    or node_payload.get("merged_docs")
                    or node_payload.get("docs")
                    or node_payload
                    or {}
                )
            state[data_field] = data
            count = len(data) if hasattr(data, "__len__") else 0
            msg.append(f"• {label}: {count} documents collected")

        # Update state with collection message
        state.setdefault('messages', []).append(AIMessage(content="\n".join(msg)))
        state["collection_debug"] = {field: len(state.get(field, {}) or {}) for field, _ in node_to_field.values()}
        
        return state

    async def run(self, state: ResearchState) -> ResearchState:
        return await self.collect(state)
