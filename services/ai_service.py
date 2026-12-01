from openai import AsyncOpenAI
class AIService:
    def __init__(self,key,model): self.client=AsyncOpenAI(api_key=key) if key else None; self.model=model
    async def ask(self,prompt,lang='uz'):
        if not self.client: return 'AI xizmati hozir sozlanmagan. Egasi OPENAI_API_KEY ni server muhitiga qo‘shishi kerak.'
        r=await self.client.chat.completions.create(model=self.model,messages=[{'role':'system','content':f'Answer clearly in language {lang}. Be concise and safe.'},{'role':'user','content':prompt}],max_tokens=900)
        return r.choices[0].message.content or 'Javob bo‘sh qaytdi.'
