# Claude Desktop setup

Ghost Reports MCP endpoint: `https://ghostreports.com/mcp` (Streamable HTTP, stateless).

## Current Claude Desktop (custom connectors)

1. Open **Customize > Connectors**.
2. Click **+ Add**, then **Add custom connector**.
3. Enter `https://ghostreports.com/mcp` and click **Continue**.
4. Under **Sign-in method**:
   - Free trial (first 10 checks) or x402: **No sign-in**.
   - Prepaid credits: **API key**, paste your `gr_live_` key, **Send as**: **Authorization: Bearer**.
5. Click **Add**. Enable it per conversation from the **+** menu, **Connectors**.

The same steps work on claude.ai. On Team and Enterprise plans, an Owner adds the connector first under **Organization settings > Connectors**.

Source: https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp
