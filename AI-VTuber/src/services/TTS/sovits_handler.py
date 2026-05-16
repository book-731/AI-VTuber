import requests
import pygame #用於播放生成的語音
import os
import time
from dotenv import load_dotenv
load_dotenv() #從.env文件加載環境變量

class SoVITSHandler:

    def __init__(self):
        #tts服務的URL
        if os.getenv("TTS_URL") is None:
            raise ValueError("請確保在環境變量中設置了TTS_URL")
        else:
            self.base_url = os.getenv("TTS_URL") #從環境變量中獲取TTS服務的URL
        #初始化pygame的混音器模組
        pygame.mixer.init()
        self.output_audio_path = "output.wav" #生成的音訊文件路徑

        if os.getenv("GPT_PATH") is None or os.getenv("SOVITS_PATH") is None:
            raise ValueError("請確保在環境變量中設置了GPT_PATH和SOVITS_PATH")
        else:
            self.gpt_path = os.getenv("GPT_PATH") #GPT生成的語音文件路徑
            self.sovits_path = os.getenv("SOVITS_PATH") #SoVITS處理後的語音文件路徑

        #參考音訊文件路徑
        if os.getenv("REFERENCE_AUDIO_PATH") is None or os.getenv("PROMPT_TEXT") is None:
            raise ValueError("請確保在環境變量中設置了REFERENCE_AUDIO_PATH和PROMPT_TEXT")
        else:
            self.reference_audio_path = os.getenv("REFERENCE_AUDIO_PATH") #請替換為你的參考音訊文件路徑
            self.prompt_text = os.getenv("PROMPT_TEXT") #請替換為你的提示文本

        self.setup_models() #設置模型權重

    #設置模型權重
    def setup_models(self):

        try:
            #設置GPT模型權重
            gpt_response = requests.get(f"{self.base_url}/set_gpt_weights", params={"weights_path": self.gpt_path})
            gpt_response.raise_for_status() #檢查請求是否成功

            #設置SoVITS模型權重
            sovits_response = requests.get(f"{self.base_url}/set_sovits_weights", params={"weights_path": self.sovits_path})
            sovits_response.raise_for_status() #檢查請求是否成功

            #設置參考音訊文件和提示文本
            url_ref =(
                f"{self.base_url}/set_refer_audio"
                f"?refer_audio_path={self.reference_audio_path}"
                f"&prompt_text={self.prompt_text}"
                f"&prompt_lang=zh"
            )
            ref_response = requests.get(url_ref, timeout=10)
            ref_response.raise_for_status()
            
            print("模型權重設置成功！")
        except Exception as e:
            print(f"模型權重設置失敗: {e}")
    
    def generate_tts(self, text):

        payload = {"text": text,
                   "text_lang": "zh", #指定文本語言為中文
                   "ref_audio_path": self.reference_audio_path, #參考音訊文件路徑
                   "prompt_text": self.prompt_text, #提示文本
                   "prompt_lang": "zh", #提示文本語言為中文
                   "media_type": "wav", #生成的音訊格式為wav
                   "streaming_mode": False #非流式生成，一次性生成完整音訊
                   }
        
        try:
            #發送post請求到TTS服務的生成端點
            response = requests.post(f"{self.base_url}/tts", json=payload ,timeout=30)

            if response.status_code == 200:
                #將生成的音訊寫入到指定的文件中
                with open(self.output_audio_path, "wb") as f:
                    f.write(response.content)

                #使用pygame播放生成的音訊文件
                pygame.mixer.music.load(self.output_audio_path)
                pygame.mixer.music.play()

                #等待音訊播放完成
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
                
                pygame.mixer.music.unload() #卸載音訊文件以釋放資源

            else:
                error_message = response.json().get("message", "未知錯誤")
                print(f"\n[TTS生成失敗]: {error_message}")
        
        except Exception as e:
            print(f"\n[TTS錯誤]: 無法連線至TTS服務 {e}")