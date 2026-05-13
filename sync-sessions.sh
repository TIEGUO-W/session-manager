#!/bin/bash
# 双向同步：先将所有项目目录的会话汇集到 d--code，再反向分发到各目录
# 用法: bash ~/.claude/sync-sessions.sh
# - 新会话：从源目录拷贝到 d--code，再分发到所有目录
# - 已有会话：如果源比目标新（内容有追加），自动更新

TARGET="$HOME/.claude/projects/d--code"

# ====== 第一阶段：汇集到 d--code ======
for dir in "$HOME/.claude/projects"/*/; do
    dirname=$(basename "$dir")
    [ "$dirname" = "d--code" ] && continue
    [ ! -d "$dir" ] && continue

    count=0
    updated=0
    for f in "$dir"*.jsonl; do
        [ ! -f "$f" ] && continue
        filename=$(basename "$f")
        if [ ! -f "$TARGET/$filename" ]; then
            cp "$f" "$TARGET/"
            count=$((count + 1))
        elif [ "$f" -nt "$TARGET/$filename" ]; then
            cp "$f" "$TARGET/"
            updated=$((updated + 1))
        fi
    done

    [ $count -gt 0 ] && echo "$dirname: 汇集了 $count 个新会话"
    [ $updated -gt 0 ] && echo "$dirname: 更新了 $updated 个已有会话"
done

# ====== 第二阶段：从 d--code 分发到各目录 ======
for dir in "$HOME/.claude/projects"/*/; do
    dirname=$(basename "$dir")
    [ "$dirname" = "d--code" ] && continue
    [ ! -d "$dir" ] && continue

    count=0
    updated=0
    for f in "$TARGET"/*.jsonl; do
        [ ! -f "$f" ] && continue
        filename=$(basename "$f")
        if [ ! -f "$dir/$filename" ]; then
            cp "$f" "$dir/"
            count=$((count + 1))
        elif [ "$f" -nt "$dir/$filename" ]; then
            cp "$f" "$dir/"
            updated=$((updated + 1))
        fi
    done

    [ $count -gt 0 ] && echo "$dirname: 分发了 $count 个新会话"
    [ $updated -gt 0 ] && echo "$dirname: 更新了 $updated 个已有会话"
done

echo "双向同步完成"
