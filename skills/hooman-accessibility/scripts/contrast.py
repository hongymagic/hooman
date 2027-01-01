"""Measure the WCAG 2.2 contrast of two opaque sRGB colours, locally or over MCP."""

import argparse
import json
import re
import sys

THRESHOLDS = {"text": 4.5, "large": 3.0, "ui": 3.0}
PROTOCOL = "2026-07-28"
LEGACY_PROTOCOLS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
SUPPORTED = [PROTOCOL, *LEGACY_PROTOCOLS]
VERSION_KEY = "io.modelcontextprotocol/protocolVersion"
CAPABILITIES_KEY = "io.modelcontextprotocol/clientCapabilities"
SERVER = {"name": "hooman-contrast", "version": "1.1.0"}
CAPABILITIES = {"tools": {}}
TOOL = {
    "name": "check_contrast",
    "description": "Check two opaque hex sRGB colours against a WCAG AA threshold.",
    "annotations": {"readOnlyHint": True, "openWorldHint": False},
    "inputSchema": {
        "type": "object",
        "properties": {
            "foreground": {"type": "string", "description": "Foreground as #RGB or #RRGGBB."},
            "background": {"type": "string", "description": "Background as #RGB or #RRGGBB."},
            "context": {"type": "string", "enum": list(THRESHOLDS), "default": "text"},
        },
        "required": ["foreground", "background"],
        "additionalProperties": False,
    },
}


def luminance(colour: str) -> float:
    if not isinstance(colour, str) or not re.fullmatch(r"#?(?:[\da-fA-F]{3}|[\da-fA-F]{6})", colour, re.ASCII):
        raise ValueError("Use an opaque sRGB colour such as #369 or #336699.")
    digits = colour.removeprefix("#")
    if len(digits) == 3:
        digits = "".join(char * 2 for char in digits)
    channels = [int(digits[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    red, green, blue = [
        channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def measure(foreground: str, background: str, context: str = "text") -> dict:
    if not isinstance(context, str) or context not in THRESHOLDS:
        raise ValueError("Choose text, large or ui for the context.")
    darker, lighter = sorted((luminance(foreground), luminance(background)))
    ratio = (lighter + 0.05) / (darker + 0.05)
    return {
        "foreground": foreground, "background": background, "context": context,
        "ratio": ratio, "minimum": THRESHOLDS[context], "passes": ratio >= THRESHOLDS[context],
    }


def error(request_id, code: int, message: str, **data) -> dict:
    detail = {"code": code, "message": message}
    if data:
        detail["data"] = data
    return {"jsonrpc": "2.0", "id": request_id, "error": detail}


def respond(request, *, legacy: bool = False) -> dict | None:
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0" or not isinstance(request.get("method"), str):
        return error(None, -32600, "Invalid JSON-RPC request")
    if "id" not in request:
        return None
    request_id = request["id"]
    if type(request_id) not in (int, str):
        return error(None, -32600, "Invalid request ID")
    method = request["method"]
    params = request.get("params", {})
    if not isinstance(params, dict):
        return error(request_id, -32602, "Expected an object for params")

    meta = params.get("_meta", {})
    if not isinstance(meta, dict):
        return error(request_id, -32602, "Expected an object for _meta")
    # Older stdio clients negotiate once. Current requests can arrive in any order.
    modern = (method == "server/discover" or VERSION_KEY in meta or CAPABILITIES_KEY in meta
              or (method != "initialize" and not legacy))
    if modern:
        version = meta.get(VERSION_KEY)
        if not isinstance(version, str) or not isinstance(meta.get(CAPABILITIES_KEY), dict):
            return error(request_id, -32602, "Expected protocolVersion and clientCapabilities in _meta")
        if version != PROTOCOL:
            return error(request_id, -32022, "Unsupported protocol version",
                         requested=version, supported=SUPPORTED)

    if method == "server/discover":
        result = {"supportedVersions": SUPPORTED, "capabilities": CAPABILITIES}
    elif method == "initialize" and not modern:
        version = params.get("protocolVersion")
        result = {
            "protocolVersion": version if version in LEGACY_PROTOCOLS else LEGACY_PROTOCOLS[0],
            "capabilities": CAPABILITIES,
            "serverInfo": SERVER,
        }
    elif method == "ping" and not modern:
        result = {}
    elif method == "tools/list":
        result = {"tools": [TOOL]}
    elif method == "tools/call":
        if params.get("name") != TOOL["name"]:
            return error(request_id, -32602, "Unknown tool")
        args = params.get("arguments", {})
        if not isinstance(args, dict):
            return error(request_id, -32602, "Expected an object for arguments")
        try:
            if args.keys() - TOOL["inputSchema"]["properties"].keys():
                raise ValueError("Expected foreground, background and optional context")
            measured = measure(args.get("foreground"), args.get("background"), args.get("context", "text"))
        except ValueError as exc:
            result = {"isError": True, "content": [{"type": "text", "text": str(exc)}]}
        else:
            result = {"content": [{"type": "text", "text": json.dumps(measured)}]}
            if modern:
                result["structuredContent"] = measured
    else:
        return error(request_id, -32601, "Unknown method")
    if modern:
        result["resultType"] = "complete"
        result["_meta"] = {"io.modelcontextprotocol/serverInfo": SERVER}
        if method in ("server/discover", "tools/list"):
            result.update(ttlMs=0, cacheScope="private")
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def serve() -> None:
    legacy = False
    for line in sys.stdin:
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            response = error(None, -32700, "Invalid JSON")
        else:
            response = respond(request, legacy=legacy)
            if response and "result" in response and request["method"] == "initialize":
                legacy = True
        if response is not None:
            print(json.dumps(response), flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("colours", nargs="*", metavar="COLOUR")
    parser.add_argument("--context", choices=THRESHOLDS, default="text")
    parser.add_argument("--mcp", action="store_true", help="serve check_contrast over stdio")
    args = parser.parse_args()
    if args.mcp:
        if args.colours:
            parser.error("Supply colours through MCP arguments in server mode.")
        serve()
        return 0
    if len(args.colours) != 2:
        parser.error("Supply a foreground and background colour.")
    try:
        result = measure(*args.colours, args.context)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result))
    return 0 if result["passes"] else 1


if __name__ == "__main__":
    sys.exit(main())
