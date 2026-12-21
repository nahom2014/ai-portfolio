Description of Tool-use

1. My code sends the message and the list of tools, each with a name, description and input scema.
2. Claude replies with stop_reason:"tool_use", plus the tool name, its inputs and a unique id.
3. My code runs the function, for example calls Get /availability.
4. My code sends the result back as a tool_result with the matching tool_use_id. It also send Claude's previous response back unchanged.
5. Claude writes the final answer, or asks for another tool.

A tool's description is what Claude reads to decide whether to call the tool and what to put in its inputs. A vague description leads to wrong calls, so I need to say what the tool does, when to use it, and what it returns.