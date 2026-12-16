#!/usr/bin/env bash
# Claude Code PostToolUse 훅: Claude 가 backend/**.py 를 고친 직후 ruff 로 정리한다.
# 자동으로 못 고친 위반은 stderr + exit 2 로 Claude 에게 돌려줘서 고치게 한다.
# 등록: .claude/settings.json 의 hooks.PostToolUse
set -u

root="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"
backend="$root/backend"

# backend venv 의 python·ruff 를 쓴다 (Windows: Scripts, Linux·Mac: bin). venv 가 없으면 조용히 넘어간다
if [ -x "$backend/.venv/Scripts/python.exe" ]; then
  bin="$backend/.venv/Scripts"
elif [ -x "$backend/.venv/bin/python" ]; then
  bin="$backend/.venv/bin"
else
  exit 0
fi

# 입력 JSON 의 tool_input.file_path 가 backend 아래 .py 일 때만 그 경로를 받는다
file=$("$bin/python" -c '
import json, os, sys
path = json.load(sys.stdin).get("tool_input", {}).get("file_path") or ""
base = os.path.realpath(sys.argv[1])
path = os.path.realpath(path) if path else ""
print(path if path.endswith(".py") and path.startswith(base + os.sep) else "")
' "$backend") || exit 0
[ -n "$file" ] || exit 0

cd "$backend" || exit 0  # pyproject.toml 의 [tool.ruff] 설정을 읽게 한다
# check --fix 먼저, format 나중 (ruff 권장 순서: fix 가 지운 자리를 format 이 정리)
out=$("$bin/ruff" check --fix --quiet "$file" 2>&1)
status=$?
"$bin/ruff" format --quiet "$file"
if [ $status -ne 0 ]; then
  echo "ruff 가 자동으로 못 고친 위반이 있어요. 고쳐 주세요:" >&2
  echo "$out" >&2
  exit 2
fi
