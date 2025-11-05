from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod
from loguru import logger
from src.models.llm_wrapper import LLMFactory
from src.models.schemas import AgentResponse, AgentState
from src.callbacks.domain_filter import CallbackManager
import uuid
from datetime import datetime


class BaseAgent(ABC):
    """Base class for all agents."""
    
    def __init__(
        self,
        name: str,
        instruction: str,
        model: Optional[str] = None,
        tools: Optional[List] = None,
        callback_manager: Optional[CallbackManager] = None
    ):
        self.name = name
        self.instruction = instruction
        self.model = model
        self.tools = tools or []
        self.callback_manager = callback_manager or CallbackManager()
        
        # Initialize LLM
        self.llm = LLMFactory.get_llm(model)
        
        # State management
        self.state = AgentState(
            session_id=str(uuid.uuid4()),
            current_step="initialized"
        )
        
        logger.info(f"Initialized agent: {name}")
    
    @abstractmethod
    async def execute(self, user_input: str, context: Dict = None) -> AgentResponse:
        """
        Execute the agent's main logic.
        
        Args:
            user_input: Input from the user
            context: Additional context
            
        Returns:
            AgentResponse with results
        """
        pass
    
    async def call_llm(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7
    ) -> str:
        """
        Call the LLM with a prompt.
        
        Args:
            prompt: The prompt to send
            system: System message
            temperature: Temperature for generation
            
        Returns:
            LLM response
        """
        
        try:
            system = system or self.instruction
            
            response = await self.llm.generate(
                prompt=prompt,
                system=system,
                temperature=temperature
            )
            
            logger.debug(f"LLM response length: {len(response)}")
            return response
            
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            raise
    
    async def call_tool(
        self,
        tool_name: str,
        args: Dict[str, Any],
        context: Dict = None
    ) -> Any:
        """
        Call a tool with callbacks.
        
        Args:
            tool_name: Name of the tool to call
            args: Arguments for the tool
            context: Execution context
            
        Returns:
            Tool result
        """
        
        context = context or {}
        
        # Execute before callbacks
        modified_args = self.callback_manager.execute_before(
            tool_name,
            args,
            context
        )
        
        # Check if callback blocked execution
        if isinstance(modified_args, dict) and 'error' in modified_args:
            logger.warning(f"Tool execution blocked: {modified_args['error']}")
            return modified_args
        
        # Find and execute tool
        tool = self._find_tool(tool_name)
        
        if not tool:
            error_msg = f"Tool not found: {tool_name}"
            logger.error(error_msg)
            return {"error": error_msg}
        
        try:
            # Execute the tool
            result = await tool.execute(**modified_args)
            
            # Execute after callbacks
            result = self.callback_manager.execute_after(
                tool_name,
                modified_args,
                result,
                context
            )
            
            logger.info(f"Tool {tool_name} executed successfully")
            return result
            
        except Exception as e:
            error_msg = f"Tool execution failed: {str(e)}"
            logger.error(error_msg)
            return {"error": error_msg}
    
    def _find_tool(self, tool_name: str):
        """Find a tool by name."""
        
        for tool in self.tools:
            if tool.name == tool_name:
                return tool
        return None
    
    def update_state(self, step: str, context: Dict = None):
        """Update agent state."""
        
        self.state.current_step = step
        self.state.last_updated = datetime.now()
        
        if context:
            self.state.context.update(context)
        
        logger.debug(f"State updated: {step}")
    
    def add_to_process_log(self, message: str):
        """Add entry to process log."""
        
        self.state.process_log.append(message)
        logger.debug(f"Process log: {message}")
    
    def get_process_log(self) -> List[str]:
        """Get the process log."""
        return self.state.process_log.copy()
    
    def reset_state(self):
        """Reset agent state."""
        
        self.state = AgentState(
            session_id=str(uuid.uuid4()),
            current_step="initialized"
        )
        logger.info(f"Agent {self.name} state reset")


class Tool:
    """Base class for tools."""
    
    def __init__(self, name: str, description: str, function):
        self.name = name
        self.description = description
        self.function = function
    
    async def execute(self, **kwargs):
        """Execute the tool."""
        
        try:
            # If function is async
            if hasattr(self.function, '__call__'):
                import inspect
                if inspect.iscoroutinefunction(self.function):
                    return await self.function(**kwargs)
                else:
                    return self.function(**kwargs)
            else:
                return self.function(**kwargs)
                
        except Exception as e:
            logger.error(f"Tool {self.name} execution error: {e}")
            raise