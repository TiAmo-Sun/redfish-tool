import requests
from typing import Optional, Dict, Any, List
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class RedfishService:
    def __init__(self, timeout: int = 30):
        self.timeout = timeout
    
    def query(
        self, 
        ip: str, 
        path: str, 
        username: str, 
        password: str
    ) -> Dict[str, Any]:
        url = path.replace("{{ip}}", ip)
        
        try:
            response = requests.get(
                url,
                auth=(username, password),
                verify=False,
                timeout=self.timeout,
                headers={"Accept": "application/json"}
            )
            
            if response.status_code == 401:
                return {"error": "认证失败，请检查用户名和密码", "status_code": 401}
            
            if response.status_code == 404:
                return {"error": f"资源不存在: {url}", "status_code": 404}
            
            if not response.ok:
                return {
                    "error": f"请求失败: HTTP {response.status_code}", 
                    "status_code": response.status_code
                }
            
            try:
                return response.json()
            except ValueError:
                return {"error": "响应不是有效的 JSON 格式", "status_code": 200}
                
        except requests.exceptions.Timeout:
            return {"error": f"连接超时 ({self.timeout}秒)", "status_code": None}
        except requests.exceptions.ConnectionError as e:
            return {"error": f"连接失败: {str(e)}", "status_code": None}
        except requests.exceptions.RequestException as e:
            return {"error": f"请求异常: {str(e)}", "status_code": None}
    
    def batch_query(
        self,
        ips: List[str],
        path: str,
        params: List[str],
        username: str,
        password: str
    ) -> List[Dict[str, Any]]:
        from utils.jsonpath import extract_values
        
        results = []
        for ip in ips:
            ip = ip.strip()
            if not ip or ip.startswith("#"):
                continue
            
            data = self.query(ip, path, username, password)
            
            if "error" in data:
                results.append({
                    "ip": ip,
                    "error": data["error"],
                    "status": "failed"
                })
            else:
                extracted = {"ip": ip, "status": "success"}
                for param in params:
                    value = extract_values(data, param)
                    extracted[param] = value[0] if value else None
                results.append(extracted)
        
        return results

redfish_service = RedfishService()
