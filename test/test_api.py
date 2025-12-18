#!/usr/bin/env python3
"""
API 测试脚本
用于测试 Insight AI 服务的各个接口
"""

import requests
import json
import sys
import time
from typing import Dict, Any


class APITester:
    """API 测试类"""

    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        初始化测试器

        Args:
            base_url: API 服务的基础 URL
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.timeout = 30  # 30 秒超时

    def test_health_check(self) -> Dict[str, Any]:
        """测试健康检查接口"""
        print("🔍 测试健康检查接口...")
        try:
            response = self.session.get(f"{self.base_url}/health")
            result = {
                "endpoint": "/health",
                "method": "GET",
                "status_code": response.status_code,
                "success": response.status_code == 200,
                "response": response.json() if response.status_code == 200 else response.text
            }

            if result["success"]:
                print("✅ 健康检查通过")
            else:
                print(f"❌ 健康检查失败: {response.status_code}")

            return result

        except requests.exceptions.RequestException as e:
            print(f"❌ 健康检查请求失败: {e}")
            return {
                "endpoint": "/health",
                "method": "GET",
                "success": False,
                "error": str(e)
            }

    def test_chat_api(self, question: str = "你好，请介绍一下你自己") -> Dict[str, Any]:
        """测试聊天 API 接口"""
        print(f"💬 测试聊天 API 接口，问题: {question}")
        try:
            payload = {"question": question}
            response = self.session.post(
                f"{self.base_url}/api/v1/chat",
                json=payload,
                headers={"Content-Type": "application/json"}
            )

            result = {
                "endpoint": "/api/v1/chat",
                "method": "POST",
                "status_code": response.status_code,
                "success": response.status_code == 200,
                "payload": payload
            }

            if response.status_code == 200:
                data = response.json()
                result["response"] = data
                print(f"✅ 聊天 API 响应成功    问题: {data.get('question', 'N/A')}")
                print(f"   回答: {data.get('answer', 'N/A')[:100]}...")
                print(f"   模型: {data.get('model_used', 'N/A')}")
            elif response.status_code == 503:
                result["response"] = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                print("⚠️  AI 服务不可用 (503)")
            else:
                result["response"] = response.text
                print(f"❌ 聊天 API 失败: {response.status_code}")

            return result

        except requests.exceptions.RequestException as e:
            print(f"❌ 聊天 API 请求失败: {e}")
            return {
                "endpoint": "/api/v1/chat",
                "method": "POST",
                "success": False,
                "error": str(e),
                "payload": payload
            }

    def test_stream_chat_api(self, question: str = "1") -> Dict[str, Any]:
        """测试流式聊天 API 接口"""
        print(f"🌊 测试流式聊天 API 接口，问题: {question}")
        try:
            payload = {"question": question}
            response = self.session.post(
                f"{self.base_url}/api/v1/chat/stream",
                json=payload,
                stream=True
            )

            result = {
                "endpoint": "/api/v1/chat/stream",
                "method": "POST",
                "status_code": response.status_code,
                "success": response.status_code == 200,
                "payload": payload,
                "chunks": []
            }

            if response.status_code == 200:
                print("✅ 流式聊天 API 连接成功，开始接收数据...")
                full_content = ""
                chunk_count = 0

                for chunk in response.iter_lines():
                    if chunk:
                        chunk = chunk.decode('utf-8')
                        if chunk.startswith('data: '):
                            try:
                                data = json.loads(chunk[6:])  # 移除 'data: ' 前缀
                                chunk_count += 1
                                content = data.get('output', {}).get('content', '')
                                metadata = data.get('metadata', {})
                                finish_reason = metadata.get('finishReason')

                                result["chunks"].append({
                                    "chunk": chunk_count,
                                    "content": content,
                                    "finish_reason": finish_reason
                                })

                                if content:
                                    full_content += content
                                    print(content, end="", flush=True)

                                if finish_reason:
                                    print()
                                    print(f"   结束原因: {finish_reason}")
                                    prompt_tokens = metadata.get('prompt_tokens', '')
                                    completion_tokens = metadata.get('completion_tokens', '')
                                    if prompt_tokens and completion_tokens:
                                        print(f"   本次对话消耗 输入token {prompt_tokens}, 输出token {completion_tokens}")
                                    print("   流式响应结束")
                                    break

                            except json.JSONDecodeError:
                                print(f"   解析 JSON 失败: {chunk}")

                result["full_content"] = full_content
                result["total_chunks"] = chunk_count
                print()
                print(f"✅ 流式聊天完成，共收到 {chunk_count} 个数据块")

            else:
                result["response"] = response.text
                print(f"❌ 流式聊天 API 失败: {response.status_code}\n{response.text}")

            return result

        except requests.exceptions.RequestException as e:
            print(f"❌ 流式聊天 API 请求失败: {e}")
            return {
                "endpoint": "/api/v1/chat/stream",
                "method": "GET",
                "success": False,
                "error": str(e),
                "payload": payload
            }

    def run_all_tests(self) -> Dict[str, Any]:
        """运行所有测试"""
        print("🚀 开始运行 Insight AI API 测试套件")
        print(f"📍 目标服务: {self.base_url}")
        print("-" * 50)

        results = {
            "timestamp": time.time(),
            "base_url": self.base_url,
            "tests": {}
        }

        # 测试健康检查
        # results["tests"]["health"] = self.test_health_check()
        # print()

        # 测试聊天 API
        # results["tests"]["chat"] = self.test_chat_api()
        # print()

        # 测试流式聊天 API
        results["tests"]["stream_chat"] = self.test_stream_chat_api()
        print()

        # 汇总结果
        print("📊 测试结果汇总:")
        print("-" * 50)

        success_count = 0
        total_tests = len(results["tests"])

        for test_name, test_result in results["tests"].items():
            status = "✅ 通过" if test_result.get("success", False) else "❌ 失败"
            print(f"   {test_name}: {status}")
            if test_result.get("success"):
                success_count += 1

        print(f"\n🎯 测试完成: {success_count}/{total_tests} 通过")

        if success_count == total_tests:
            print("🎉 所有测试通过！服务运行正常。")
            results["overall_success"] = True
        else:
            print("⚠️  部分测试失败，请检查服务状态。")
            results["overall_success"] = False

        return results


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="Insight AI API 测试脚本")
    parser.add_argument(
        "--url",
        default="http://localhost:8000",
        help="API 服务的基础 URL (默认: http://localhost:8000)"
    )
    parser.add_argument(
        "--output",
        help="保存测试结果到 JSON 文件"
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="静默模式，只输出最终结果"
    )

    args = parser.parse_args()

    tester = APITester(args.url)

    if not args.quiet:
        results = tester.run_all_tests()
    else:
        # 静默模式下只运行测试，不打印详细信息
        results = tester.run_all_tests()
        success = results.get("overall_success", False)
        print("✅ 通过" if success else "❌ 失败")

    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"📄 测试结果已保存到: {args.output}")

    # 返回退出码
    sys.exit(0 if results.get("overall_success", False) else 1)


if __name__ == "__main__":
    main()
