import httpx
async def translate(text, target):
    async with httpx.AsyncClient(timeout=20) as c:
        r=await c.get('https://api.mymemory.translated.net/get',params={'q':text,'langpair':f'auto|{target}'})
        r.raise_for_status(); data=r.json()
        if data.get('responseStatus') != 200: raise ValueError('Tarjima xizmati javob bermadi')
        return data['responseData']['translatedText']
