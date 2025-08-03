from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from llm_toolkit import get_tool_by_slug, validate_input, render_prompt, call_llm, validate_output

app = FastAPI()

class ToolInput(BaseModel):
    inputs: dict

@app.post("/api/tool/{slug}")
async def handle_tool(slug: str, body: ToolInput):
    tool = await get_tool_by_slug(slug)
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")

    is_valid, error = validate_input(tool['input_schema'], body.inputs)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error)

    prompt = render_prompt(tool['prompt_template'], body.inputs)
    raw_output = await call_llm(tool, prompt)

    is_valid, parsed = validate_output(tool['output_schema'], raw_output)
    if not is_valid:
        raise HTTPException(status_code=500, detail="LLM output invalid")

    return { "result": parsed }
