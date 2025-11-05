import asyncio
from loguru import logger
from config.settings import settings
from src.agents.coordinator import CoordinatorAgent
from src.utils.logger import setup_logging


async def main():
    """Run the AI News Podcast Agent."""
    
    # Setup logging
    setup_logging()
    
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    
    try:
        # Initialize coordinator agent
        coordinator = CoordinatorAgent()
        
        logger.info("Coordinator agent initialized successfully")
        
        # Execute workflow
        user_input = "Find me the latest AI news for NASDAQ-listed US companies"
        
        logger.info(f"Processing request: {user_input}")
        
        response = await coordinator.execute(user_input)
        
        if response.success:
            logger.info("✓ Workflow completed successfully")
            logger.info(f"Report saved: {response.data.get('report_file')}")
            logger.info(f"Audio generated: {response.data.get('audio_file')}")
            
            print("\n" + "="*60)
            print("WORKFLOW COMPLETED SUCCESSFULLY")
            print("="*60)
            print(f"\nReport: {response.data.get('report_file')}")
            print(f"Audio: {response.data.get('audio_file')}")
            print("\nProcess Log:")
            for log in response.data.get('process_log', []):
                print(f"  - {log}")
            print("="*60 + "\n")
        else:
            logger.error("✗ Workflow failed")
            logger.error(f"Errors: {response.errors}")
            
            print("\n" + "="*60)
            print("WORKFLOW FAILED")
            print("="*60)
            print(f"\nMessage: {response.message}")
            print(f"Errors: {response.errors}")
            print("="*60 + "\n")
        
    except Exception as e:
        logger.error(f"Application error: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    asyncio.run(main())