from tools_agent import tool_agent_loop
from exec_agent import exec_agent_loop
from summary_agent import summary_agent_loop
import tools # Direct import to access tools.tools_registry
import inspect

if __name__ == "__main__":
    # User prompt
    user_input = input("Prompt: ")
        
    # 1. Determine which tool(s) are appropriate for the task
    # tool_agent_loop returns a dict like {"tool_name_str": "description"} or {}
    selected_tools_dict = tool_agent_loop(user_input)
    
    tool_execution_results = [] # Renamed from tool_result_list for clarity

    if not selected_tools_dict:
        print("No suitable tool found for your request.")
        # summary_agent_loop will be called with an empty tool_execution_results
        # and should indicate that no action was taken.
    else:
        print(f"Selected tool(s): {', '.join(selected_tools_dict.keys())}")

        # Prepare a mapping from tool name string to function object
        tool_functions_by_name = {func.__name__: func for func in tools.tools_registry.keys()}

        for tool_name_str, tool_description in selected_tools_dict.items():
            if tool_name_str not in tool_functions_by_name:
                print(f"Error: Tool '{tool_name_str}' selected by agent but not found in registry.")
                tool_execution_results.append({
                    "tool": tool_name_str,
                    "output": f"Error: Tool '{tool_name_str}' is not registered.",
                    "error": True
                })
                continue

            tool_function_obj = tool_functions_by_name[tool_name_str]
            
            try:
                source_code = inspect.getsource(tool_function_obj)
            except TypeError as e: # Handles built-in functions or other non-inspectable callables
                source_code = f"Source code not available for {tool_name_str}: {e}"


            # 2. Determine command/execution syntax (arguments) for the selected tool
            # exec_agent_loop's signature is (user_prompt: str, tool_name: str, tool_source_code: str)
            # It returns a dict of arguments e.g. {"query": "AI news"} or {} if failed
            print(f"Determining arguments for {tool_name_str}...")
            extracted_args = exec_agent_loop(user_input, tool_name_str, source_code)
            
            if not extracted_args or not isinstance(extracted_args, dict):
                print(f"Could not determine arguments for {tool_name_str}.")
                tool_execution_results.append({
                    "tool": tool_name_str,
                    "output": f"Error: Could not determine arguments for the tool '{tool_name_str}'.",
                    "error": True
                })
            else:
                # 3. Execute the tool with extracted arguments
                print(f"Executing {tool_name_str} with arguments: {extracted_args}")
                try:
                    # Assumes tool function accepts arguments as keywords
                    output = tool_function_obj(**extracted_args)
                    tool_execution_results.append({
                        "tool": tool_name_str,
                        "output": output,
                        "error": False # Explicitly mark success
                    })
                    print(f"Output from {tool_name_str}: {output}")
                except Exception as e:
                    print(f"Error executing {tool_name_str}: {e}")
                    tool_execution_results.append({
                        "tool": tool_name_str,
                        "output": f"Error: Tool execution failed for '{tool_name_str}': {str(e)}",
                        "error": True
                    })
    
    # 4. Summarize findings and format
    print("\nGenerating summary...")
    # summary_agent_loop signature is (user_original_prompt: str, tool_results_history_list: list)
    summary = summary_agent_loop(user_input, tool_execution_results)
    print("\nSummary:")
    print(summary)