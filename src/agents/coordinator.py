from typing import Dict, List
from loguru import logger
from src.agents.base_agent import BaseAgent, Tool
from src.tools.search_tool import SearchTool
from src.tools.financial_tool import FinancialTool
from src.tools.file_tool import FileTool
from src.tools.tts_tool import TTSTool
from src.models.schemas import (
    AgentResponse,
    AINewsReport,
    NewsStory,
    PodcastScript
)
from src.callbacks.domain_filter import (
    DomainFilterCallback,
    FreshnessFilterCallback,
    LoggingCallback,
    CallbackManager
)
import re
from datetime import datetime


class CoordinatorAgent(BaseAgent):
    """
    Coordinator agent that orchestrates the entire workflow:
    1. Search for news
    2. Fetch financial data
    3. Generate report
    4. Create podcast script
    5. Generate audio
    """
    
    def __init__(self):
        # Initialize tools
        self.search_tool = SearchTool()
        self.financial_tool = FinancialTool()
        self.file_tool = FileTool()
        self.tts_tool = TTSTool()
        
        # Create callback manager
        callback_manager = CallbackManager()
        callback_manager.add_before_callback(DomainFilterCallback())
        callback_manager.add_before_callback(FreshnessFilterCallback())
        callback_manager.add_before_callback(LoggingCallback())
        callback_manager.add_after_callback(LoggingCallback())
        
        # Define tools
        tools = [
            Tool(
                name="search",
                description="Search for AI news articles",
                function=self.search_tool.search_with_domain_filter
            ),
            Tool(
                name="get_financial_context",
                description="Get financial data for stock tickers",
                function=self.financial_tool.get_financial_context
            ),
            Tool(
                name="save_report",
                description="Save markdown report to file",
                function=self.file_tool.save_news_to_markdown
            ),
            Tool(
                name="generate_audio",
                description="Generate podcast audio",
                function=self.tts_tool.generate_podcast_audio
            )
        ]
        
        instruction = """
        You are an AI News Research Coordinator. Your job is to:
        1. Search for the latest AI news
        2. Identify companies and their stock tickers
        3. Fetch financial data for those companies
        4. Create a structured report
        5. Generate a podcast script
        6. Create audio for the podcast
        
        Always work systematically through these steps and provide clear status updates.
        """
        
        super().__init__(
            name="coordinator_agent",
            instruction=instruction,
            tools=tools,
            callback_manager=callback_manager
        )
    
    async def execute(
        self,
        user_input: str,
        context: Dict = None
    ) -> AgentResponse:
        """
        Execute the full workflow.
        
        Args:
            user_input: User's request
            context: Additional context
            
        Returns:
            AgentResponse with results
        """
        
        try:
            self.update_state("starting")
            
            # Step 1: Acknowledge request
            self.add_to_process_log("Starting AI news research workflow")
            
            # Step 2: Search for news
            self.update_state("searching")
            news_results = await self._search_news()
            
            if not news_results:
                return AgentResponse(
                    success=False,
                    message="No news articles found",
                    errors=["Search returned no results"]
                )
            
            # Step 3: Extract tickers and get financial data
            self.update_state("fetching_financial_data")
            tickers = self._extract_tickers(news_results)
            financial_data = {}
            
            if tickers:
                financial_data = self.financial_tool.get_financial_context(tickers)
            
            # Step 4: Create structured report
            self.update_state("creating_report")
            report = self._create_report(news_results, financial_data)
            
            # Step 5: Save report
            markdown_content = self._format_as_markdown(report)
            save_result = self.file_tool.save_news_to_markdown(
                "ai_research_report.md",
                markdown_content
            )
            
            # Step 6: Create podcast script
            self.update_state("creating_podcast_script")
            podcast_script = await self._create_podcast_script(report)
            
            # Step 7: Generate audio
            self.update_state("generating_audio")
            audio_result = self.tts_tool.generate_podcast_audio(
                podcast_script,
                "ai_today_podcast"
            )
            
            self.update_state("completed")
            
            return AgentResponse(
                success=True,
                message="Successfully completed AI news research workflow",
                data={
                    "report": report.dict(),
                    "report_file": save_result.get("file_path"),
                    "audio_file": audio_result.get("file_path"),
                    "process_log": self.get_process_log()
                }
            )
            
        except Exception as e:
            logger.error(f"Workflow execution failed: {e}")
            return AgentResponse(
                success=False,
                message="Workflow execution failed",
                errors=[str(e)]
            )
    
    async def _search_news(self) -> List:
        """Search for AI news articles."""
        
        context = {"process_log": []}
        
        results = await self.call_tool(
            "search",
            {"query": "AI artificial intelligence news", "max_results": 5},
            context
        )
        
        # Update process log from context
        if "process_log" in context:
            for log in context["process_log"]:
                self.add_to_process_log(log)
        
        return results
    
    def _extract_tickers(self, news_results: List) -> List[str]:
        """Extract stock tickers from news results."""
        
        # Use LLM to extract tickers
        # For now, simple extraction based on known patterns
        tickers = []
        
        # Common AI company tickers
        known_tickers = {
            "nvidia": "NVDA",
            "microsoft": "MSFT",
            "google": "GOOGL",
            "alphabet": "GOOGL",
            "amazon": "AMZN",
            "meta": "META",
            "facebook": "META",
            "apple": "AAPL",
            "tesla": "TSLA",
            "ibm": "IBM",
            "oracle": "ORCL",
            "salesforce": "CRM",
            "adobe": "ADBE"
        }
        
        for result in news_results:
            text = (result.title + " " + result.snippet).lower()
            
            for company, ticker in known_tickers.items():
                if company in text and ticker not in tickers:
                    tickers.append(ticker)
        
        self.add_to_process_log(f"Extracted tickers: {', '.join(tickers)}")
        return tickers
    
    def _create_report(
        self,
        news_results: List,
        financial_data: Dict[str, str]
    ) -> AINewsReport:
        """Create structured news report."""
        
        stories = []
        
        for result in news_results[:5]:  # Top 5 stories
            # Try to match ticker to story
            ticker = "N/A"
            company = "N/A"
            financial_context = "No financial data"
            
            # Simple matching logic
            text = (result.title + " " + result.snippet).lower()
            
            ticker_map = {
                "nvidia": ("Nvidia", "NVDA"),
                "microsoft": ("Microsoft", "MSFT"),
                "google": ("Google", "GOOGL"),
                "amazon": ("Amazon", "AMZN"),
                "meta": ("Meta", "META"),
                "apple": ("Apple", "AAPL")
            }
            
            for key, (comp, tick) in ticker_map.items():
                if key in text:
                    company = comp
                    ticker = tick
                    financial_context = financial_data.get(ticker, "No financial data")
                    break
            
            story = NewsStory(
                company=company,
                ticker=ticker,
                summary=result.title,
                why_it_matters=result.snippet[:200],
                financial_context=financial_context,
                source_domain=result.source,
                url=result.url,
                process_log=", ".join(self.get_process_log())
            )
            
            stories.append(story)
        
        report = AINewsReport(
            title="AI Industry News Report",
            report_summary=f"Latest AI news covering {len(stories)} major developments",
            stories=stories
        )
        
        self.add_to_process_log(f"Created report with {len(stories)} stories")
        return report
    
    def _format_as_markdown(self, report: AINewsReport) -> str:
        """Format report as markdown."""
        
        md = f"# {report.title}\n\n"
        md += f"*Generated: {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}*\n\n"
        md += f"## Summary\n\n{report.report_summary}\n\n"
        md += "## Top Headlines\n\n"
        
        for idx, story in enumerate(report.stories, 1):
            md += f"### {idx}. {story.summary}\n\n"
            md += f"**Company:** {story.company} ({story.ticker})\n\n"
            md += f"**Market Data:** {story.financial_context}\n\n"
            md += f"**Why It Matters:** {story.why_it_matters}\n\n"
            md += f"**Source:** [{story.source_domain}]({story.url})\n\n"
            md += "---\n\n"
        
        md += "## Data Sourcing Notes\n\n"
        for log in self.get_process_log():
            md += f"- {log}\n"
        
        return md
    
    async def _create_podcast_script(self, report: AINewsReport) -> str:
        """Create podcast script from report."""
        
        prompt = f"""
        Create a conversational podcast script between two hosts:
        - Joe (enthusiastic, excited)
        - Jane (analytical, thoughtful)
        
        They are discussing the following AI news:
        
        {report.report_summary}
        
        Stories:
        {chr(10).join([f"- {s.summary}" for s in report.stories])}
        
        Make it natural, engaging, and informative. Use this format:
        Joe: [text]
        Jane: [text]
        
        Keep it to about 2-3 minutes of dialogue.
        """
        
        script = await self.call_llm(prompt, temperature=0.8)
        
        # Save script
        self.file_tool.save_podcast_script("podcast_script.txt", script)
        
        self.add_to_process_log("Created podcast script")
        return script