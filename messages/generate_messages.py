#!/usr/bin/env python3
"""Generate the PhREC message header and protocol documentation."""

from __future__ import annotations

import argparse
import difflib
import subprocess
import sys
from pathlib import Path
from typing import Any

platformio_import = globals().get("Import")
if callable(platformio_import):
    platformio_import("env")
    ROOT = Path(globals()["env"].subst("$PROJECT_DIR"))
else:
    ROOT = Path(sys.argv[0]).resolve().parent.parent

REQUIREMENTS_PATH = ROOT / "messages" / "requirements.txt"

try:
    import yaml
except ModuleNotFoundError as exc:
    if exc.name != "yaml":
        raise
    print("PyYAML is missing; installing message-generator requirements.")
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "-r",
            str(REQUIREMENTS_PATH),
        ],
        check=True,
    )
    import yaml


SCHEMA_PATH = ROOT / "messages" / "protocol.yaml"
HEADER_PATH = ROOT / "include" / "messages_definitions.h"
DOCS_PATH = ROOT / "docs" / "messages.md"
FRAME_BITS = 32
CRC_BITS = 8
MESSAGE_ID_BITS = 6
BODY_BITS = FRAME_BITS - CRC_BITS


def load_schema() -> dict[str, Any]:
    with SCHEMA_PATH.open(encoding="utf-8") as schema_file:
        schema = yaml.safe_load(schema_file)
    if not isinstance(schema, dict):
        raise ValueError("The protocol schema root must be a mapping.")
    return schema


def validate_schema(schema: dict[str, Any]) -> None:
    messages = schema.get("messages")
    types = schema.get("types", [])
    api = schema.get("api", {})
    if not isinstance(messages, list) or not isinstance(types, list):
        raise ValueError("'messages' and 'types' must be lists.")
    capacity = api.get("message_buffer_capacity")
    handlers = api.get("handlers")
    if not isinstance(capacity, int) or capacity <= 0:
        raise ValueError("'api.message_buffer_capacity' must be a positive integer.")
    if not isinstance(handlers, list) or not handlers or any(
        not isinstance(handler, str) for handler in handlers
    ):
        raise ValueError("'api.handlers' must be a list of function names.")
    if len(handlers) != len(set(handlers)):
        raise ValueError("'api.handlers' cannot contain duplicates.")

    constants: dict[str, dict[str, Any]] = {}
    ids: dict[int, str] = {}
    for message in messages:
        constant = message.get("constant")
        message_id = message.get("id")
        if not isinstance(constant, str) or not isinstance(message_id, int):
            raise ValueError("Every message needs a string constant and integer id.")
        if constant in constants:
            raise ValueError(f"Duplicate message constant: {constant}")
        if not 0 <= message_id < (1 << MESSAGE_ID_BITS):
            raise ValueError(f"Message ID out of range for {constant}: {message_id}")
        if message_id in ids:
            raise ValueError(
                f"Message ID {message_id} is used by {ids[message_id]} and {constant}."
            )
        constants[constant] = message
        ids[message_id] = constant

        if message.get("reserved"):
            continue
        fields = message.get("fields")
        if not isinstance(fields, list):
            raise ValueError(f"{constant} needs a fields list.")
        total_bits = MESSAGE_ID_BITS if message.get("has_message_id") else 0
        reserved_bits = message.get("reserved_bits", 0)
        if not isinstance(reserved_bits, int) or reserved_bits < 0:
            raise ValueError(f"Invalid reserved bit count for {constant}.")
        field_names: set[str] = set()
        for field in fields:
            name = field.get("name")
            bits = field.get("bits")
            if not isinstance(name, str) or not isinstance(bits, int) or bits <= 0:
                raise ValueError(f"Invalid field in {constant}: {field!r}")
            if name in field_names or name == "id":
                raise ValueError(f"Duplicate or reserved field name in {constant}: {name}")
            field_names.add(name)
            total_bits += bits
        total_bits += reserved_bits
        if total_bits != BODY_BITS:
            raise ValueError(
                f"{constant} fields total {total_bits} bits; expected {BODY_BITS}."
            )
    type_names: set[str] = set()
    members = {
        message["member"] for message in messages if message.get("member")
    }
    for message_type in types:
        name = message_type.get("name")
        if not isinstance(name, str) or name in type_names:
            raise ValueError(f"Invalid or duplicate supporting type name: {name!r}")
        type_names.add(name)
        member = message_type.get("member")
        if not isinstance(member, str) or member in members:
            raise ValueError(f"Invalid or duplicate union member for type {name}.")
        members.add(member)
        fields = message_type.get("fields")
        if not isinstance(fields, list):
            raise ValueError(f"{name} needs a fields list.")
        total_bits = 0
        for field in fields:
            if not isinstance(field.get("name"), str):
                raise ValueError(f"Invalid field in supporting type {name}: {field!r}")
            bits = field.get("bits")
            if not isinstance(bits, int) or bits <= 0:
                raise ValueError(f"Invalid field width in supporting type {name}: {field!r}")
            total_bits += bits
        if total_bits != BODY_BITS:
            raise ValueError(
                f"{name} fields total {total_bits} bits; expected {BODY_BITS}."
            )

    for message in messages:
        for linked_constant in (message.get("response"), message.get("response_to")):
            if linked_constant and linked_constant not in constants:
                raise ValueError(
                    f"{message['constant']} references unknown message {linked_constant}."
                )
        if message.get("response") and message.get("response_to"):
            raise ValueError(
                f"{message['constant']} cannot have both 'response' and 'response_to'."
            )
        if message.get("response"):
            response = constants[message["response"]]
            if response.get("id") != ((~message["id"]) & ((1 << MESSAGE_ID_BITS) - 1)):
                raise ValueError(
                    f"{message['constant']} response ID does not complement its request ID."
                )
        if message.get("response_to"):
            request = constants[message["response_to"]]
            if request.get("id") != ((~message["id"]) & ((1 << MESSAGE_ID_BITS) - 1)):
                raise ValueError(
                    f"{message['constant']} ID does not complement its request ID."
                )


def generate_header(schema: dict[str, Any]) -> str:
    messages = schema["messages"]
    lines = [
        "/* Generated by messages/generate_messages.py from messages/protocol.yaml. */",
        "#ifndef PHREC_MESSAGES_DEFINITIONS_H",
        "#define PHREC_MESSAGES_DEFINITIONS_H",
        "",
        "#include <stdint.h>",
        "",
        "/* Message IDs */",
    ]
    for message in messages:
        lines.append(f"#define {message['constant']} {message['id']}")

    lines.extend(["", "#ifdef __cplusplus", 'extern "C" {', "#endif", ""])
    for message in messages:
        if message.get("reserved"):
            continue
        lines.extend(_generate_struct(message["struct_name"], message["fields"], message.get("has_message_id", True)))
        lines.append("")
    for message_type in schema.get("types", []):
        lines.extend(_generate_struct(message_type["name"], message_type["fields"], False))
        lines.append("")

    lines.extend(
        [
            "/* Basic message structure for packing and unpacking messages. */",
            "typedef union {",
            "    uint32_t raw;",
            "",
            "    uint32_t id : 6;",
            "",
            "    /* First 24 bits of the message, used for CRC-8 calculation. */",
            "    uint8_t body[3];",
            "    uint8_t bytes[4];",
            "",
        ]
    )
    for message in messages:
        if message.get("member"):
            lines.append(f"    {message['struct_name']} {message['member']};")
    for message_type in schema.get("types", []):
        lines.append(f"    {message_type['name']} {message_type['member']};")
    lines.extend(
        [
            "} Message;",
            "",
            "#ifdef __cplusplus",
            "}",
            "#endif",
            "",
            f"#define MESSAGE_BUFFER_CAPACITY {schema['api']['message_buffer_capacity']}",
            "",
            "#ifdef __cplusplus",
            'extern "C" {',
            "#endif",
            "",
            "typedef struct {",
            "    Message messages[MESSAGE_BUFFER_CAPACITY];",
            "    uint8_t count;",
            "} MessageBuffer;",
            "",
            "static inline MessageBuffer MessageBuffer_Empty(void) {",
            "    MessageBuffer buffer = {0};",
            "    return buffer;",
            "}",
            "",
            "typedef MessageBuffer (*MessageHandler)(Message msg);",
            "",
        ]
    )
    for handler in schema["api"]["handlers"]:
        lines.append(f"MessageBuffer {handler}(Message msg);")
    lines.extend(
        [
            "",
            "#ifdef __cplusplus",
            "}",
            "#endif",
            "",
            "#endif /* PHREC_MESSAGES_DEFINITIONS_H */",
            "",
        ]
    )
    return "\n".join(lines)


def _generate_struct(
    name: str, fields: list[dict[str, Any]], has_message_id: bool
) -> list[str]:
    lines = ["typedef struct {"]
    if has_message_id:
        lines.append("    uint32_t id : 6;")
    lines.extend(
        f"    uint32_t {field['name']} : {field['bits']};" for field in fields
    )
    lines.append(f"}} {name};")
    return lines


def generate_docs(schema: dict[str, Any]) -> str:
    protocol = schema["protocol"]
    messages = schema["messages"]
    by_constant = {message["constant"]: message for message in messages}
    lines = [
        f"# {protocol['name']}",
        "",
        "## Message Layout (Little-Endian)",
        "",
        "Bits 0-23 form the message body and bits 24-31 contain the CRC-8.",
        "",
        "Messages are divided into [Requests](#requests) and [Responses](#responses).",
        "The response ID is the six-bit bitwise complement of the request ID.",
        "",
        _markdown(protocol["description"]),
        "",
        "## Broadcast & Addressing",
        "",
        _markdown(protocol["broadcast_and_addressing"]),
        "",
        "## Crosstalk",
        "",
        _markdown(protocol["crosstalk"]),
        "",
        "# Requests",
        "",
    ]
    for message in messages:
        if message["category"] == "request":
            lines.extend(_generate_message_docs(message, by_constant))

    lines.extend(["# Responses", ""])
    types_by_name = {item["name"]: item for item in schema.get("types", [])}
    for message in messages:
        if message["category"] != "response":
            continue
        lines.extend(_generate_message_docs(message, by_constant))
        for type_name in message.get("related_types", []):
            lines.extend(_generate_type_docs(types_by_name[type_name]))
    return "\n".join(lines).rstrip() + "\n"


def _generate_message_docs(
    message: dict[str, Any], by_constant: dict[str, dict[str, Any]]
) -> list[str]:
    display_id = message.get("display_id", message["id"])
    lines = [
        f"## {display_id} : {message['name']}",
        "",
    ]
    if message.get("reserved"):
        lines.extend([_markdown(message["description"]), ""])
    else:
        lines.extend(
            _field_table(
                _fields_with_reserved_bits(message),
                message.get("has_message_id", True),
                message["id"],
            )
        )
        lines.extend(["", _markdown(message["description"]), ""])
    for config in message.get("configs", []):
        if config == message["configs"][0]:
            lines.extend(["**Config States:**", ""])
        lines.append(f"- `{config.split(':', 1)[0]}`: {config.split(':', 1)[1].strip()}")
    if message.get("configs"):
        lines.append("")
    if message.get("response"):
        response = by_constant[message["response"]]
        lines.extend(
            [
                f"**Response:** [{response.get('display_id', response['id'])} : "
                f"{response['name']}]({_anchor(response)})",
                "",
            ]
        )
    if message.get("response_to"):
        request = by_constant[message["response_to"]]
        lines.extend(
            [
                f"**Response to:** [{request['id']} : {request['name']}]"
                f"({_anchor(request)})",
                "",
            ]
        )
    return lines


def _generate_type_docs(message_type: dict[str, Any]) -> list[str]:
    return [
        f"### {message_type['name']}",
        "",
        *_field_table(message_type["fields"], False),
        "",
        _markdown(message_type["description"]),
        "",
    ]


def _fields_with_reserved_bits(message: dict[str, Any]) -> list[dict[str, Any]]:
    fields = list(message["fields"])
    reserved_bits = message.get("reserved_bits", 0)
    if reserved_bits:
        fields.append(
            {"name": "reserved", "label": "Reserved", "bits": reserved_bits}
        )
    return fields


def _field_table(
    fields: list[dict[str, Any]], has_message_id: bool, message_id: int | None = None
) -> list[str]:
    table_fields = []
    if has_message_id:
        table_fields.append(
            {
                "label": format(message_id, f"0{MESSAGE_ID_BITS}b"),
                "bits": MESSAGE_ID_BITS,
            }
        )
    table_fields.extend(fields)
    labels: list[str] = []
    bit_offset = 0
    for field in table_fields:
        end = bit_offset + field["bits"] - 1
        labels.append(f"{bit_offset}:{end} ({field['bits']}b)")
        bit_offset = end + 1
    labels.append(f"{BODY_BITS}:{FRAME_BITS - 1} ({CRC_BITS}b)")
    values = [
        field.get("label", field.get("name", "")).replace("|", r"\|")
        for field in table_fields
    ]
    values.append("CRC-8")
    separator = ["---"] * len(labels)
    return [
        " | ".join(labels),
        " | ".join(separator),
        " | ".join(values),
    ]


def _anchor(message: dict[str, Any]) -> str:
    title = f"{message.get('display_id', message['id'])} : {message['name']}"
    slug = title.lower().replace(" ", "-")
    slug = "".join(char for char in slug if char.isalnum() or char == "-")
    return f"#{slug}"


def _markdown(text: str) -> str:
    return text.strip()


def write_or_check(path: Path, expected: str, check: bool) -> bool:
    actual = path.read_text(encoding="utf-8") if path.exists() else ""
    if actual == expected:
        print(f"Up to date: {path.relative_to(ROOT)}")
        return True
    if check:
        print(f"Out of date: {path.relative_to(ROOT)}")
        diff = difflib.unified_diff(
            actual.splitlines(),
            expected.splitlines(),
            fromfile=str(path.relative_to(ROOT)),
            tofile="generated",
            lineterm="",
        )
        print("\n".join(list(diff)[:80]))
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(expected, encoding="utf-8", newline="\n")
    print(f"Generated: {path.relative_to(ROOT)}")
    return True


def generate_outputs(check: bool = False) -> int:
    try:
        schema = load_schema()
        validate_schema(schema)
        outputs = (
            (HEADER_PATH, generate_header(schema)),
            (DOCS_PATH, generate_docs(schema)),
        )
        results = [write_or_check(path, content, check) for path, content in outputs]
        return 0 if all(results) else 1
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="check whether generated files are up to date without writing them",
    )
    args = parser.parse_args(argv)
    return generate_outputs(args.check)


if callable(platformio_import):
    if generate_outputs() != 0:
        raise RuntimeError("Message generation failed.")
elif __name__ == "__main__":
    raise SystemExit(main())
