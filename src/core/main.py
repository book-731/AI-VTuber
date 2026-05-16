import requests #導入requests模組
import json #導入json模組
import time #導入time模組
import os #導入os模組
from .config import SYSTEM_PROMPT, MAX_HISTORY,ENABLE_TTS #從config模組導入配置參數
from ..services.TTS.sovits_handler import SoVITSHandler #從TTS服務模組導入SoVITSHandler類
from dotenv import load_dotenv #導入dotenv模組
load_dotenv() #從.env文件加載環境變量


class AI_VTuber:
    def __init__(self):
        #設定 Ollama API 的 URL 和模型名稱
        if os.getenv("LLM_API_URL") is None or os.getenv("MODEL_NAME") is None:
            raise ValueError("請確保在環境變量中設置了LLM_API_URL和MODEL_NAME") 
        else:
            self.ollama_url = os.getenv("LLM_API_URL") #從環境變量中獲取Ollama API的URL
            self.model_name = os.getenv("MODEL_NAME") #從環境變量中獲取所使用的llm模型名稱

        #初始化對話歷史，第一條消息是系統提示，用於設定AI VTuber的人設和說話風格
        self.message = []
        self.message.append({
            "role": "system",
            "content": SYSTEM_PROMPT
        })

        #如果啟用TTS功能，初始化SoVITS處理器
        if ENABLE_TTS:
            print("正在初始化TTS處理器...")
            self.tts_handler = SoVITSHandler()

        
    def generate_response(self, user_message):
        self.message.append({"role": "user", "content": user_message}) #將觀眾留言添加到對話歷史中
        
        if len(self.message) > MAX_HISTORY: #限制對話歷史的長度，避免過長導致性能問題
            self.message = [self.message[0]] + self.message[-MAX_HISTORY:] #保留系統提示和最近的MAX_HISTORY條對話歷史
        #向Ollama API發送請求
        payload = {
            "model": self.model_name,
            "messages": self.message,
            "stream": False
        }

        try:
            response = requests.post(self.ollama_url, json=payload, timeout=10) #發送POST請求到Ollama API，10秒超時
            response.raise_for_status() #檢查請求是否成功
            ai_content = response.json().get("message", {}).get("content", "").strip() #從API回應中提取生成的文本
            self.message.append({"role": "assistant", "content": ai_content}) #將AI VTuber的回應添加到對話歷史中
            
            return ai_content #返回生成的文本，去除前後空白
        
        except requests.exceptions.RequestException as e: #處理API請求異常
            print(f"API請求失敗: {e}")
            return "抱歉，我現在有點忙，稍後再試吧！" #返回錯誤提示
        
    def run(self):
        while True:
            user_message = input("觀眾留言: ") #模擬觀眾留言輸入
            if user_message.lower() == "exit":
                break #輸入exit退出程式

            print("AI VTuber思考中...",end="\r") #模擬AI VTuber思考過程
            reply = self.generate_response(user_message) #生成AI VTuber的回應
            print(" " * 20, end="\r") #清除思考中的提示
            print(f"AI VTuber回應: {reply}") #輸出AI VTuber的回應

            if ENABLE_TTS:
                self.tts_handler.generate_tts(reply) #將reply文本傳遞給TTS生成語音

if __name__ == "__main__":
    bot = AI_VTuber() #創建AI VTuber實例
    bot.run() #運行AI VTuber
