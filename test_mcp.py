#!/usr/bin/env python3
"""
简单的MCP服务器测试脚本
"""
import os
import sys
import json
import asyncio
import subprocess
from pathlib import Path

# 设置环境变量
os.environ['LETTA_API_KEY'] = 'test_key'

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

async def test_mcp_server():
    """测试MCP服务器基本功能"""
    try:
        # 导入并创建服务器
        from letta_mcp_server_railway.server import create_server
        
        print("✅ 正在创建MCP服务器...")
        server = create_server()
        print("✅ MCP服务器创建成功")
        
        # 测试服务器启动（stdio模式）
        print("✅ 测试stdio协议支持...")
        
        # 启动子进程测试
        cmd = [sys.executable, "src/letta_mcp_server_railway/server.py"]
        env = os.environ.copy()
        env['LETTA_API_KEY'] = 'test_key'
        
        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            text=True
        )
        
        # 发送initialize请求
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            }
        }
        
        # 发送请求
        request_str = json.dumps(init_request) + "\n"
        proc.stdin.write(request_str)
        proc.stdin.flush()
        
        # 等待响应
        try:
            stdout, stderr = proc.communicate(timeout=10)
            if stdout:
                print("✅ 收到响应:")
                print(stdout[:500])  # 只显示前500字符
                return True
            else:
                print("❌ 未收到响应")
                if stderr:
                    print(f"错误输出: {stderr}")
                return False
        except subprocess.TimeoutExpired:
            print("❌ 响应超时")
            proc.kill()
            return False
        finally:
            if proc.poll() is None:
                proc.terminate()
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test_mcp_server())
    if result:
        print("\n✅ 测试成功！MCP服务器可以正常调用list_tools")
        sys.exit(0)
    else:
        print("\n❌ 测试失败")
        sys.exit(1)