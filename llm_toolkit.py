import json
import asyncpg
import openai
from jsonschema import validate, ValidationError
from jinja2 import Template

DATABASE_URL = "postgresql://user:pass@localhost:5432/micro_saas"

async def get_tool_by_slug(slug):
    conn = await asyncpg.connect(DATABASE_URL)
    row = await conn.fetchrow("SELECT * FROM micro_saas_tools WHERE slug=$1 AND enabled=true", slug)
    await conn.close()
    return dict(row) if row else None

def validate_input(schema, inputs):
    try:
        validate(instance=inputs, schema=schema)
        return True, None
    except ValidationError as e:
        return False, str(e)

def render_prompt(template_str, inputs):
    template = Template(template_str)
    return template.render(**inputs)

async def call_llm(tool, prompt):
    openai.api_key = tool.get('api_key') or 'your-api-key'
    model = tool.get('model', 'gpt-4')

    response = await openai.ChatCompletion.acreate(
        model=model,
        messages=[{ "role": "user", "content": prompt }],
        temperature=tool.get('temperature', 0.7)
    )
    return response.choices[0].message.content

def validate_output(schema, output):
    try:
        parsed = { "result": output }
        validate(instance=parsed, schema=schema)
        return True, parsed
    except ValidationError as e:
        return False, str(e)
