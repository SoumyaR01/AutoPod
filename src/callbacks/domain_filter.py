from typing import Dict, Optional, Any
from loguru import logger
from config.settings import settings


class DomainFilterCallback:
    """Callback to filter search queries by domain."""
    
    def __init__(
        self,
        whitelist: Optional[list] = None,
        blacklist: Optional[list] = None
    ):
        self.whitelist = whitelist or settings.WHITELIST_DOMAINS
        self.blacklist = blacklist or settings.BLOCKED_DOMAINS
    
    def before_tool(
        self,
        tool_name: str,
        args: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Filter domains before search execution.
        
        Args:
            tool_name: Name of the tool being called
            args: Arguments passed to the tool
            context: Execution context
            
        Returns:
            Modified args or None to proceed unchanged
        """
        
        if tool_name != "search":
            return None
        
        query = args.get("query", "")
        
        # Check for blocked domains
        for domain in self.blacklist:
            if f"site:{domain}" in query.lower() or domain.replace(".org", "").replace(".com", "") in query:
                logger.warning(f"Blocked query targeting {domain}: {query}")
                
                # Return error instead of executing
                return {
                    "error": "blocked_source",
                    "reason": f"Searches targeting {domain} are not allowed. Please use professional news sources."
                }
        
        # Add whitelist domains if not already specified
        if not any(f"site:{domain}" in query.lower() for domain in self.whitelist):
            whitelist_query = " OR ".join([f"site:{domain}" for domain in self.whitelist])
            args['query'] = f"{query} {whitelist_query}"
            logger.info(f"Modified query to enforce whitelist: {args['query']}")
        
        return args
    
    def after_tool(
        self,
        tool_name: str,
        args: Dict[str, Any],
        result: Any,
        context: Dict[str, Any]
    ) -> Any:
        """
        Process results after tool execution.
        
        Args:
            tool_name: Name of the tool
            args: Arguments that were passed
            result: Tool execution result
            context: Execution context
            
        Returns:
            Modified result or original result
        """
        
        if tool_name != "search":
            return result
        
        # Extract domains from results
        if isinstance(result, list):
            domains = []
            for item in result:
                if hasattr(item, 'source'):
                    domains.append(item.source)
            
            if domains:
                unique_domains = sorted(list(set(domains)))
                log_entry = f"Sources used: {', '.join(unique_domains)}"
                
                # Add to context
                if 'process_log' not in context:
                    context['process_log'] = []
                context['process_log'].append(log_entry)
                
                logger.info(log_entry)
        
        return result


class FreshnessFilterCallback:
    """Callback to enforce data freshness."""
    
    def __init__(self, default_timelimit: str = "w"):
        self.default_timelimit = default_timelimit
    
    def before_tool(
        self,
        tool_name: str,
        args: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Add time filter to search queries.
        
        Args:
            tool_name: Name of the tool
            args: Tool arguments
            context: Execution context
            
        Returns:
            Modified args or None
        """
        
        if tool_name != "search":
            return None
        
        # Add timelimit if not specified
        if 'timelimit' not in args or not args['timelimit']:
            args['timelimit'] = self.default_timelimit
            logger.info(f"Added timelimit: {self.default_timelimit}")
            
            # Add to process log
            if 'process_log' not in context:
                context['process_log'] = []
            context['process_log'].append(
                f"Filter applied: Results from last {self._timelimit_description(self.default_timelimit)}"
            )
        
        return args
    
    def _timelimit_description(self, timelimit: str) -> str:
        """Convert timelimit code to description."""
        
        mapping = {
            'd': 'day',
            'w': 'week',
            'm': 'month',
            'y': 'year'
        }
        return mapping.get(timelimit, 'period')


class LoggingCallback:
    """Callback for logging and transparency."""
    
    def before_tool(
        self,
        tool_name: str,
        args: Dict[str, Any],
        context: Dict[str, Any]
    ) -> None:
        """Log before tool execution."""
        
        logger.info(f"Executing tool: {tool_name}")
        logger.debug(f"Tool args: {args}")
        
        # Add to process log
        if 'process_log' not in context:
            context['process_log'] = []
        context['process_log'].append(f"Tool called: {tool_name}")
    
    def after_tool(
        self,
        tool_name: str,
        args: Dict[str, Any],
        result: Any,
        context: Dict[str, Any]
    ) -> Any:
        """Log after tool execution."""
        
        logger.info(f"Tool {tool_name} completed")
        
        # Add to process log
        if 'process_log' in context:
            context['process_log'].append(f"Tool {tool_name} completed successfully")
        
        return result


class CallbackManager:
    """Manager for all callbacks."""
    
    def __init__(self):
        self.before_callbacks = []
        self.after_callbacks = []
    
    def add_before_callback(self, callback):
        """Add a before-tool callback."""
        self.before_callbacks.append(callback)
        logger.debug(f"Added before callback: {callback.__class__.__name__}")
    
    def add_after_callback(self, callback):
        """Add an after-tool callback."""
        self.after_callbacks.append(callback)
        logger.debug(f"Added after callback: {callback.__class__.__name__}")
    
    def execute_before(
        self,
        tool_name: str,
        args: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute all before callbacks."""
        
        current_args = args.copy()
        
        for callback in self.before_callbacks:
            if hasattr(callback, 'before_tool'):
                result = callback.before_tool(tool_name, current_args, context)
                
                if result is not None:
                    if isinstance(result, dict) and 'error' in result:
                        # Callback blocked the execution
                        return result
                    current_args = result
        
        return current_args
    
    def execute_after(
        self,
        tool_name: str,
        args: Dict[str, Any],
        result: Any,
        context: Dict[str, Any]
    ) -> Any:
        """Execute all after callbacks."""
        
        current_result = result
        
        for callback in self.after_callbacks:
            if hasattr(callback, 'after_tool'):
                current_result = callback.after_tool(
                    tool_name,
                    args,
                    current_result,
                    context
                )
        
        return current_result