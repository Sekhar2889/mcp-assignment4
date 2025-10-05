import os
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import asyncio
import openai
from concurrent.futures import TimeoutError
import time
import argparse

# Load environment variables from .env file
load_dotenv()

# Access your API key and initialize OpenAI client correctly
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY environment variable is required. Please set it in your .env file or environment.")
client = openai.OpenAI(api_key=api_key)

max_iterations = 7
last_response = None
iteration = 0
iteration_response = []

async def generate_with_timeout(client, prompt, timeout=10):
    """Generate content with a timeout"""
    print("Starting LLM generation...")
    try:
        # Convert the synchronous OpenAI call to run in a thread
        loop = asyncio.get_event_loop()
        response = await asyncio.wait_for(
            loop.run_in_executor(
                None, 
                lambda: client.chat.completions.create(
                    model="gpt-4",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=1000,
                    temperature=0.1
                )
            ),
            timeout=timeout
        )
        print("LLM generation completed")
        return response
    except TimeoutError:
        print("LLM generation timed out!")
        raise
    except Exception as e:
        print(f"Error in LLM generation: {e}")
        raise

def reset_state():
    """Reset all global variables to their initial state"""
    global last_response, iteration, iteration_response
    last_response = None
    iteration = 0
    iteration_response = []

async def main(input_text="INDIA", mode="textedit", email_recipient=None):
    reset_state()  # Reset at the start of main
    print(f"Starting main execution with input text: '{input_text}' in {mode} mode...")
    
    # Store the final answer for display/sending
    stored_final_answer = None
    final_answer_count = 0
    
    try:
        # Create MCP server connections based on mode
        print(f"Establishing connection to MCP server(s) for mode: {mode}...")
        
        # Always connect to the main calculator server
        calculator_server_params = StdioServerParameters(
            command="python",
            args=["example_mcp_server.py"]
        )
        
        # Connect to Gmail server if email mode is selected
        gmail_server_params = None
        if mode == "email":
            gmail_server_params = StdioServerParameters(
                command="python",
                args=["gmail_mcp_server.py"]
            )

        # Connect to calculator server
        async with stdio_client(calculator_server_params) as (calc_read, calc_write):
            print("Calculator connection established, creating session...")
            async with ClientSession(calc_read, calc_write) as calc_session:
                print("Calculator session created, initializing...")
                await calc_session.initialize()
                
                # Get available tools from calculator server
                print("Requesting tool list from calculator server...")
                calc_tools_result = await calc_session.list_tools()
                calc_tools = calc_tools_result.tools
                print(f"Successfully retrieved {len(calc_tools)} calculator tools")
                
                # Connect to Gmail server if needed
                gmail_session = None
                gmail_tools = []
                if mode == "email":
                    try:
                        async with stdio_client(gmail_server_params) as (gmail_read, gmail_write):
                            print("Gmail connection established, creating session...")
                            async with ClientSession(gmail_read, gmail_write) as gmail_session:
                                print("Gmail session created, initializing...")
                                await gmail_session.initialize()
                                
                                # Get Gmail tools
                                print("Requesting tool list from Gmail server...")
                                gmail_tools_result = await gmail_session.list_tools()
                                gmail_tools = gmail_tools_result.tools
                                print(f"Successfully retrieved {len(gmail_tools)} Gmail tools")
                                
                                # Run the main logic with Gmail available
                                await run_main_logic(calc_session, gmail_session, calc_tools, gmail_tools, mode, input_text, email_recipient)
                    except Exception as e:
                        print(f"Warning: Failed to connect to Gmail server: {e}")
                        print("Falling back to TextEdit mode...")
                        # Run main logic without Gmail
                        await run_main_logic(calc_session, None, calc_tools, [], "textedit", input_text, email_recipient)
                else:
                    # Run main logic without Gmail
                    await run_main_logic(calc_session, None, calc_tools, [], mode, input_text, email_recipient)

    except Exception as e:
        print(f"Error in main execution: {e}")
        import traceback
        traceback.print_exc()
    finally:
        reset_state()  # Reset at the end of main

async def run_main_logic(calc_session, gmail_session, calc_tools, gmail_tools, mode, input_text, email_recipient):
    """Run the main logic with the available sessions"""
    global iteration, last_response, iteration_response
    
    # Initialize local variables
    final_answer_count = 0
    
    # Combine tools
    tools = calc_tools + gmail_tools
    print(f"Total tools available: {len(tools)}")

    # Create system prompt with available tools
    print("Creating system prompt...")
    print(f"Number of tools: {len(tools)}")
    
    try:
        tools_description = []
        for i, tool in enumerate(tools):
            try:
                # Get tool properties
                params = tool.inputSchema
                desc = getattr(tool, 'description', 'No description available')
                name = getattr(tool, 'name', f'tool_{i}')
                
                # Format the input schema in a more readable way
                if 'properties' in params:
                    param_details = []
                    for param_name, param_info in params['properties'].items():
                        param_type = param_info.get('type', 'unknown')
                        param_details.append(f"{param_name}: {param_type}")
                    params_str = ', '.join(param_details)
                else:
                    params_str = 'no parameters'

                tool_desc = f"{i+1}. {name}({params_str}) - {desc}"
                tools_description.append(tool_desc)
                print(f"Added description for tool: {tool_desc}")
            except Exception as e:
                print(f"Error processing tool {i}: {e}")
                tools_description.append(f"{i+1}. Error processing tool")
        
        tools_description = "\n".join(tools_description)
        print("Successfully created tools description")
    except Exception as e:
        print(f"Error creating tools description: {e}")
        tools_description = "Error loading tools"
    
    print("Created system prompt...")
    
    # Create mode-specific system prompt
    if mode == "textedit":
        mode_instructions = """- After giving FINAL_ANSWER, you MUST display the result in TextEdit by calling these tools in sequence:
  1. open_textedit - to open TextEdit application
  2. draw_textedit_rectangle - to draw a rectangle
  3. add_textedit_text - to add the final answer text inside the rectangle
  4. maximize_textedit_window - to maximize the window

CRITICAL: If you have already given FINAL_ANSWER and see guidance messages about TextEdit, you MUST call open_textedit instead of giving FINAL_ANSWER again.

Examples:
- FUNCTION_CALL: add|5|3
- FUNCTION_CALL: strings_to_chars_to_int|INDIA
- FINAL_ANSWER: [42]
- FUNCTION_CALL: open_textedit
- FUNCTION_CALL: draw_textedit_rectangle
- FUNCTION_CALL: add_textedit_text
- FUNCTION_CALL: maximize_textedit_window"""
    else:  # email mode
        mode_instructions = f"""- After giving FINAL_ANSWER, you MUST send the result via email by calling:
  send_math_result_email|{email_recipient}|[result]|{input_text}

CRITICAL EMAIL RULES:
- NEVER call send_math_result_email more than ONCE with the same parameters
- If you see that send_math_result_email was already called successfully, DO NOT call it again
- If you see error messages about email credentials, DO NOT keep retrying the same call
- Only call send_math_result_email ONCE per execution

Examples:
- FUNCTION_CALL: add|5|3
- FUNCTION_CALL: strings_to_chars_to_int|INDIA
- FINAL_ANSWER: [42]
- FUNCTION_CALL: send_math_result_email|{email_recipient}|42|{input_text}"""

    system_prompt = f"""You are a math agent solving problems in iterations. You have access to various mathematical tools.

Available tools:
{tools_description}

You must respond with EXACTLY ONE line in one of these formats (no additional text):
1. For function calls:
   FUNCTION_CALL: function_name|param1|param2|...
   
2. For final answers:
   FINAL_ANSWER: [number]

Important:
- When a function returns multiple values, you need to process all of them
- Only give FINAL_ANSWER when you have completed all necessary calculations
- Do not repeat function calls with the same parameters
{mode_instructions}

DO NOT include any explanations or additional text.
Your entire response should be a single line starting with either FUNCTION_CALL: or FINAL_ANSWER:"""

    query = f"""Find the ASCII values of characters in {input_text} and then return sum of exponentials of those values. """
    print("Starting iteration loop...")
    
    # Use global iteration variables
    global iteration, last_response, iteration_response
    
    while iteration < max_iterations:
        iteration += 1
        print(f"\n--- Iteration {iteration} ---")
        print(f"AT THE TIME OF ITERATION {iteration}: iteration_response: {iteration_response}")
        if last_response is None:
            current_query = query
        else:
            # Build context from iteration results and recent guidance messages
            context_parts = []
            
            # Include iteration results
            for result in iteration_response:
                if "In the" in result and "iteration you called" in result and "returned" in result:
                    context_parts.append(result)
            
            # Include recent guidance messages (last 2 messages)
            guidance_messages = []
            for result in iteration_response:
                if ("Next step:" in result or "Now I need to" in result or 
                    "I already gave" in result or "Math calculation complete" in result):
                    guidance_messages.append(result)
            
            # Add the most recent guidance messages
            if guidance_messages:
                context_parts.extend(guidance_messages[-2:])  # Last 2 guidance messages
            
            # Add explicit email call tracking for email mode
            if mode == "email":
                email_calls = []
                for result in iteration_response:
                    if "send_math_result_email" in result and "called" in result:
                        email_calls.append(result)
                if email_calls:
                    context_parts.append(f"IMPORTANT: Email function has been called {len(email_calls)} time(s). Do NOT call send_math_result_email again.")
            
            if context_parts:
                current_query = query + "\n\n" + " ".join(context_parts) + "  What should I do next?"
            else:
                current_query = query + "  What should I do next?"

        # Get model's response with timeout
        print("Preparing to generate LLM response...")
        prompt = f"{system_prompt}\n\nQuery: {current_query}"
        print(f"DEBUG: Current query being sent to LLM: {current_query}")
        try:
            response = await generate_with_timeout(client, prompt)
            time.sleep(2)
            response_text = response.choices[0].message.content.strip()
            print(f"LLM Response: {response_text}")
            
            # Find the FUNCTION_CALL line in the response
            for line in response_text.split('\n'):
                line = line.strip()
                if line.startswith("FUNCTION_CALL:"):
                    response_text = line
                    break
            
        except Exception as e:
            print(f"Failed to get LLM response: {e}")
            break


        if response_text.startswith("FUNCTION_CALL:"):
            _, function_info = response_text.split(":", 1)
            parts = [p.strip() for p in function_info.split("|")]
            func_name, params = parts[0], parts[1:]
            
            print(f"\nDEBUG: Raw function info: {function_info}")
            print(f"DEBUG: Split parts: {parts}")
            print(f"DEBUG: Function name: {func_name}")
            print(f"DEBUG: Raw parameters: {params}")
            
            try:
                # Check for duplicate email calls in email mode
                if mode == "email" and func_name == "send_math_result_email":
                    # Check if this exact call has been made before
                    call_signature = f"{func_name}|{'|'.join(params)}"
                    for result in iteration_response:
                        if call_signature in result and "called" in result:
                            print(f"DEBUG: Duplicate email call detected: {call_signature}")
                            iteration_response.append(f"SKIPPED: Duplicate email call {call_signature} - already executed")
                            continue  # Skip this iteration
                
                # Find the matching tool to get its input schema
                tool = next((t for t in tools if t.name == func_name), None)
                if not tool:
                    print(f"DEBUG: Available tools: {[t.name for t in tools]}")
                    raise ValueError(f"Unknown tool: {func_name}")

                print(f"DEBUG: Found tool: {tool.name}")
                print(f"DEBUG: Tool schema: {tool.inputSchema}")

                # Prepare arguments according to the tool's input schema
                arguments = {}
                schema_properties = tool.inputSchema.get('properties', {})
                print(f"DEBUG: Schema properties: {schema_properties}")

                for param_name, param_info in schema_properties.items():
                    if not params:  # Check if we have enough parameters
                        raise ValueError(f"Not enough parameters provided for {func_name}")
                        
                    value = params.pop(0)  # Get and remove the first parameter
                    param_type = param_info.get('type', 'string')
                    
                    print(f"DEBUG: Converting parameter {param_name} with value {value} to type {param_type}")
                    
                    # Convert the value to the correct type based on the schema
                    if param_type == 'integer':
                        arguments[param_name] = int(value)
                    elif param_type == 'number':
                        arguments[param_name] = float(value)
                    elif param_type == 'array':
                        # Handle array input
                        if isinstance(value, str):
                            value = value.strip('[]').split(',')
                        arguments[param_name] = [int(x.strip()) for x in value]
                    else:
                        arguments[param_name] = str(value)

                print(f"DEBUG: Final arguments: {arguments}")
                print(f"DEBUG: Calling tool {func_name}")
                
                # Determine which server to call based on tool name
                if func_name in [tool.name for tool in gmail_tools] and gmail_session:
                    result = await gmail_session.call_tool(func_name, arguments=arguments)
                else:
                    result = await calc_session.call_tool(func_name, arguments=arguments)
                
                print(f"DEBUG: Raw result: {result}")
                
                # Get the full result content
                if hasattr(result, 'content'):
                    print("DEBUG: Result has content attribute")
                    # Handle multiple content items
                    if isinstance(result.content, list):
                        iteration_result = [
                            item.text if hasattr(item, 'text') else str(item)
                            for item in result.content
                        ]
                    else:
                        iteration_result = str(result.content)
                else:
                    print("DEBUG: Result has no content attribute")
                    iteration_result = str(result)
                    
                print(f"DEBUG: Final iteration result: {iteration_result}")
                
                # Format the response based on result type
                if isinstance(iteration_result, list):
                    result_str = f"[{', '.join(iteration_result)}]"
                else:
                    result_str = str(iteration_result)
                
                iteration_response.append(
                    f"In the {iteration + 1} iteration you called {func_name} with {arguments} parameters, "
                    f"and the function returned {result_str}."
                )
                last_response = iteration_result
                
                # Check if email was sent successfully and stop iterations
                if mode == "email" and func_name == "send_math_result_email":
                    if "successfully" in result_str.lower() or "sent successfully" in result_str.lower():
                        print("DEBUG: Email sent successfully - stopping iterations")
                        iteration_response.append("Email sent successfully. Task completed.")
                        break  # Exit the iteration loop

            except Exception as e:
                print(f"DEBUG: Error details: {str(e)}")
                print(f"DEBUG: Error type: {type(e)}")
                import traceback
                traceback.print_exc()
                iteration_response.append(f"Error in iteration {iteration + 1}: {str(e)}")
                break

        elif response_text.startswith("FINAL_ANSWER:"):
            print("\n=== Agent Execution Complete ===")
            print(f"DEBUG: final answer count: {final_answer_count}")
            
            final_answer_count += 1
            
            # Extract and store the final answer for display/sending
            stored_final_answer = response_text.replace("FINAL_ANSWER:", "").strip()
            
            if final_answer_count == 1:
                # First FINAL_ANSWER - proceed to mode-specific action
                iteration_response.append(f"Result: {stored_final_answer}")
                if mode == "textedit":
                    iteration_response.append("Now I need to display this in TextEdit. Next step: call open_textedit")
                else:  # email mode
                    iteration_response.append(f"Now I need to send this result via email to {email_recipient}. Next step: call send_math_result_email")
                continue  # Continue to next iteration
            else:
                # Multiple FINAL_ANSWER - force mode-specific tools
                if mode == "textedit":
                    iteration_response.append("I already gave the final answer. Now I must call open_textedit to display the result.")
                else:  # email mode
                    iteration_response.append(f"I already gave the final answer. Now I must call send_math_result_email to send the result to {email_recipient}.")
                continue
        
        
        # Don't clear iteration_response - we need to preserve the iteration results
        # Instead, we'll filter out guidance messages when building context

if __name__ == "__main__":
    # Set up argument parser
    parser = argparse.ArgumentParser(description='Math Agent with MCP Server - Calculate ASCII values and exponential sum')
    parser.add_argument('--text', '-t', 
                       default='INDIA', 
                       help='Text to calculate ASCII values for (default: INDIA)')
    parser.add_argument('--mode', '-m',
                       choices=['textedit', 'email'],
                       default='textedit',
                       help='Mode: textedit (display in TextEdit) or email (send via Gmail) (default: textedit)')
    parser.add_argument('--email', '-e',
                       help='Email recipient (required for email mode)')
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.mode == 'email' and not args.email:
        print("Error: --email is required when using email mode")
        parser.print_help()
        exit(1)
    
    print(f'Running Math Agent with text: \'{args.text}\' in {args.mode} mode')
    if args.mode == 'email':
        print(f'Email recipient: {args.email}')
    print('=' * 50)
    
    asyncio.run(main(args.text, args.mode, args.email))