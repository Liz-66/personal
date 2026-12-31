#!/bin/zsh
# 一键提交并推送到 GitHub（直连绕过本机代理）
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

MSG="${1:-update: $(date '+%Y-%m-%d %H:%M')}"
git add -A
if git diff --cached --quiet; then
  echo "没有需要提交的改动"
else
  git -c user.name="Liz-66" -c user.email="liz-66@users.noreply.github.com" commit -q -m "$MSG"
  echo "已提交: $MSG"
fi

# 绕过本机代理直连 GitHub，使用 HTTP/1.1 避免 HTTP/2 层报错
env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy \
  GIT_TERMINAL_PROMPT=0 git -c http.version=HTTP/1.1 push -u origin main
