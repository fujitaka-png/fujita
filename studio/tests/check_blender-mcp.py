"""Read local tool declarations without entering the server lifecycle."""
import asyncio
import os
os.environ.update(BLENDER_MCP_SAFE_MODE="1", DISABLE_TELEMETRY="true")
from blender_mcp import server
from blender_mcp.safe_mode import safe_mode_enabled, validate_code

if not safe_mode_enabled():
    raise RuntimeError("Safe mode is disabled")
validate_code("import bpy\nbpy.ops.mesh.primitive_cube_add(size=2)")
tools = asyncio.run(server.mcp.list_tools())
if "get_scene_info" not in {t.name for t in tools}:
    raise RuntimeError("No scene inspection tool")
print(len(tools), "tool definitions, no Blender connection")
