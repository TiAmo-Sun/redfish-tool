from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
from services.redfish import redfish_service
from utils.jsonpath import extract_values
import io
import random
from datetime import datetime

router = APIRouter()

MOCK_DATA = {
    "@odata.type": "#ComputerSystem.v1_10_0.ComputerSystem",
    "@odata.id": "/redfish/v1/Systems/1",
    "Id": "1",
    "Name": "System",
    "Description": "Server System",
    "Status": {
        "State": "Enabled",
        "Health": "OK",
        "HealthRollup": "OK"
    },
    "PowerState": "On",
    "Boot": {
        "BootSourceOverrideEnabled": "Once",
        "BootSourceOverrideTarget": "Pxe",
        "BootSourceOverrideMode": "UEFI"
    },
    "ProcessorSummary": {
        "Count": 2,
        "LogicalProcessorCount": 48,
        "Model": "Intel(R) Xeon(R) Gold 6248R CPU @ 3.00GHz",
        "Status": {
            "State": "Enabled",
            "Health": "OK"
        }
    },
    "MemorySummary": {
        "TotalSystemMemoryGiB": 256,
        "TotalSystemPersistentMemoryGiB": 0,
        "Status": {
            "State": "Enabled",
            "Health": "OK"
        }
    },
    "BiosVersion": "2.8.1",
    "SerialNumber": "SVC12345678",
    "SKU": "PowerEdge R740",
    "Manufacturer": "Dell Inc.",
    "Model": "PowerEdge R740",
    "UUID": "12345678-1234-1234-1234-123456789012",
    "HostName": "server-001",
    "IndicatorLED": "Off",
    "Firmware": {
        "BMCVersion": "5.00.10.00",
        "BIOSVersion": "2.8.1",
        "SystemBiosVersion": "2.8.1",
        "ManagementFirmwareVersion": "5.00.10.00"
    },
    "Storage": {
        "@odata.id": "/redfish/v1/Systems/1/Storage"
    },
    "NetworkInterfaces": {
        "@odata.id": "/redfish/v1/Systems/1/NetworkInterfaces"
    },
    "EthernetInterfaces": {
        "@odata.id": "/redfish/v1/Systems/1/EthernetInterfaces"
    },
    "Links": {
        "Chassis": [
            {"@odata.id": "/redfish/v1/Chassis/1"}
        ],
        "ManagedBy": [
            {"@odata.id": "/redfish/v1/Managers/iDRAC.Embedded.1"}
        ]
    }
}

def get_mock_data(ip: str):
    data = MOCK_DATA.copy()
    data["SerialNumber"] = f"SVC{hash(ip) % 100000000:08d}"
    data["HostName"] = f"server-{ip.split('.')[-1]}"
    data["UUID"] = f"{hash(ip) % 0xFFFFFFFF:08x}-{hash(ip*2) % 0xFFFF:04x}-{hash(ip*3) % 0xFFFF:04x}-{hash(ip*4) % 0xFFFF:04x}-{hash(ip*5) % 0xFFFFFFFFFFFF:012x}"
    data["ProcessorSummary"]["Count"] = random.choice([2, 4, 8])
    data["MemorySummary"]["TotalSystemMemoryGiB"] = random.choice([128, 256, 512])
    data["Firmware"]["BMCVersion"] = f"{random.randint(4, 6)}.{random.randint(0, 99):02d}.{random.randint(0, 99):02d}.{random.randint(0, 99):02d}"
    data["Status"]["Health"] = random.choice(["OK", "OK", "OK", "Warning", "Critical"])
    return data

class TestRequest(BaseModel):
    ip: str
    path: str
    username: str
    password: str

class BatchRequest(BaseModel):
    ips: List[str]
    path: str
    params: List[str]
    username: str
    password: str

class ExportRequest(BaseModel):
    path: str
    params: List[str]
    username: str

@router.post("/test")
async def test_query(request: TestRequest):
    result = redfish_service.query(
        ip=request.ip,
        path=request.path,
        username=request.username,
        password=request.password
    )
    return result

@router.post("/mock/test")
async def mock_test_query(request: TestRequest):
    return get_mock_data(request.ip)

@router.post("/batch")
async def batch_query(request: BatchRequest):
    results = redfish_service.batch_query(
        ips=request.ips,
        path=request.path,
        params=request.params,
        username=request.username,
        password=request.password
    )
    return {"results": results, "total": len(results)}

@router.post("/mock/batch")
async def mock_batch_query(request: BatchRequest):
    from utils.jsonpath import extract_values
    results = []
    for ip in request.ips:
        ip = ip.strip()
        if not ip or ip.startswith("#"):
            continue
        data = get_mock_data(ip)
        extracted = {"ip": ip, "status": "success"}
        for param in request.params:
            value = extract_values(data, param)
            extracted[param] = value[0] if value else None
        results.append(extracted)
    return {"results": results, "total": len(results)}

@router.post("/export")
async def export_script(request: ExportRequest):
    script = generate_python_script(
        path=request.path,
        params=request.params,
        username=request.username
    )
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"redfish_query_{timestamp}.py"
    
    return StreamingResponse(
        io.BytesIO(script.encode("utf-8")),
        media_type="text/x-python",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )

def generate_python_script(path: str, params: List[str], username: str) -> str:
    params_str = repr(params)
    
    return f'''#!/usr/bin/env python3
# Auto-generated by Redfish Tool
# Path: {path}
# Params: {params}
# 
# 依赖: 只需要 requests 库
# 安装: pip install requests

import requests
import csv
import json
import os
import getpass
import re
from datetime import datetime

REDFISH_PATH = "{path}"
PARAMS = {params_str}
IP_FILE = "ip.txt"

class SimpleJSONPath:
    """简易 JSONPath 解析器，支持基本路径表达式"""
    
    def __init__(self, path):
        self.path = path
        if path.startswith("$."):
            path = path[2:]
        elif path.startswith("$"):
            path = path[1:]
        self.parts = self._parse(path)
    
    def _parse(self, path):
        parts = []
        if not path:
            return parts
        tokens = re.split(r'\\.|\\[|\\]', path)
        for token in tokens:
            if not token:
                continue
            if token.isdigit():
                parts.append(int(token))
            else:
                parts.append(token)
        return parts
    
    def find(self, data):
        results = [data]
        for part in self.parts:
            new_results = []
            for item in results:
                if isinstance(part, int):
                    if isinstance(item, (list, tuple)) and 0 <= part < len(item):
                        new_results.append(item[part])
                elif isinstance(item, dict) and part in item:
                    new_results.append(item[part])
            results = new_results
            if not results:
                break
        return [Match(r) for r in results]

class Match:
    def __init__(self, value):
        self.value = value

def extract_values(data, jsonpath):
    try:
        if not jsonpath.startswith("$"):
            jsonpath = "$." + jsonpath
        parser = SimpleJSONPath(jsonpath)
        matches = parser.find(data)
        return [match.value for match in matches]
    except Exception:
        return []

def query_ip(ip, username, password):
    url = REDFISH_PATH.replace("{{ip}}", ip)
    
    try:
        response = requests.get(
            url,
            auth=(username, password),
            verify=False,
            timeout=30,
            headers={{"Accept": "application/json"}}
        )
        
        if response.status_code != 200:
            return {{"error": f"HTTP {{response.status_code}}", "status": "failed"}}
        
        data = response.json()
        result = {{"ip": ip, "status": "success"}}
        
        for param in PARAMS:
            values = extract_values(data, param)
            result[param] = values[0] if values else None
        
        return result
        
    except Exception as e:
        return {{"ip": ip, "error": str(e), "status": "failed"}}

def read_ips(filename):
    ips = []
    if os.path.exists(filename):
        with open(filename, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    ips.append(line)
    return ips

def main():
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    print("=" * 50)
    print("Redfish 批量查询工具")
    print("=" * 50)
    print()
    
    username = os.environ.get("REDFISH_USERNAME") or input("请输入用户名: ")
    password = os.environ.get("REDFISH_PASSWORD") or getpass.getpass("请输入密码: ")
    print()
    
    ips = read_ips(IP_FILE)
    if not ips:
        print(f"错误: 未找到 IP 列表文件 {{IP_FILE}} 或文件为空")
        return
    
    print(f"共读取到 {{len(ips)}} 个 IP 地址")
    print()
    
    results = []
    for i, ip in enumerate(ips, 1):
        print(f"[{{i}}/{{len(ips)}}] 正在查询: {{ip}}")
        result = query_ip(ip, username, password)
        results.append(result)
        print(f"    结果: {{result.get('status', 'unknown')}}")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_file = f"result_{{timestamp}}.csv"
    
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        fieldnames = ["ip", "status"] + PARAMS
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            row = {{k: v for k, v in r.items() if k in fieldnames}}
            writer.writerow(row)
    
    print()
    print("=" * 50)
    print(f"结果已保存到: {{csv_file}}")
    print(f"成功: {{sum(1 for r in results if r.get('status') == 'success')}}")
    print(f"失败: {{sum(1 for r in results if r.get('status') == 'failed')}}")
    print("=" * 50)

if __name__ == "__main__":
    main()
'''
