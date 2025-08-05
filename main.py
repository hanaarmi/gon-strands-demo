#!/usr/bin/env python3

import asyncio
import sys
from agent import agent


async def show_streams(stream):
    """스트리밍 응답을 실시간으로 출력"""
    print("\n💬 ", end="", flush=True)
    full_response = ""

    async for chunk in stream:
        if hasattr(chunk, 'content') and chunk.content:
            content = chunk.content
            print(content, end="", flush=True)
            full_response += content
        elif isinstance(chunk, str):
            print(chunk, end="", flush=True)
            full_response += chunk

    print("\n")
    return full_response


async def main():
    print("🤖 Knowledge Base Assistant (스트리밍)")
    print("기술/정책 문서 질문해보세요! (quit 종료)\n")

    while True:
        try:
            user_input = input("질문: ").strip()

            if user_input.lower() in ['quit', 'exit']:
                print("👋 종료!")
                break

            if not user_input:
                continue

            print("🔍 검색 중...")
            agent_stream = agent.stream_async(user_input)
            result = await show_streams(agent_stream)
            print("-" * 50)

        except KeyboardInterrupt:
            print("\n👋 종료!")
            break
        except Exception as e:
            print(f"❌ 오류: {e}\n")

if __name__ == "__main__":
    asyncio.run(main())
