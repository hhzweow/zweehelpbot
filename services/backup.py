import json

async def create_backup(db,uid):
    automations=[]
    for row in await db.all('SELECT user_id,kind,config,enabled FROM automations'):
        try:
            cfg=json.loads(row['config'])
            if int(cfg.get('owner_id',-1))==uid and row['kind'] in ('welcome','group_announcement'):
                automations.append({'chat_id':int(row['user_id']),'kind':row['kind'],'config':cfg,'enabled':int(row['enabled'])})
        except Exception:
            continue
    payload={'templates':await db.all('SELECT name,body FROM templates WHERE user_id=?',(uid,)),
             'settings':await db.all('SELECT key,value FROM user_settings WHERE user_id=?',(uid,)),
             'automations':automations}
    result=json.dumps(payload,ensure_ascii=False)
    await db.execute('INSERT INTO backups(user_id,payload) VALUES(?,?)',(uid,result))
    return json.dumps(payload,ensure_ascii=False,indent=2)

async def restore_backup(db,uid,payload,bot=None):
    data=json.loads(payload)
    if not isinstance(data,dict) or set(data)-{'templates','settings','automations'}:
        raise ValueError('Backup formati noto‘g‘ri')
    templates=data.get('templates',[]); settings=data.get('settings',[]); automations=data.get('automations',[])
    if not all(isinstance(items,list) for items in (templates,settings,automations)):
        raise ValueError('Backup ro‘yxatlari noto‘g‘ri')
    if not all(isinstance(x,dict) for x in templates+settings+automations):
        raise ValueError('Backup ichidagi ro‘yxat formati noto‘g‘ri')
    for x in templates:
        if not isinstance(x.get('name'),str) or not isinstance(x.get('body'),str): raise ValueError('Template formati noto‘g‘ri')
        await db.execute('INSERT INTO templates(user_id,name,body) VALUES(?,?,?) ON CONFLICT(user_id,name) DO UPDATE SET body=excluded.body',(uid,x['name'][:80],x['body'][:4000]))
    for x in settings:
        if not isinstance(x.get('key'),str) or not isinstance(x.get('value'),str): raise ValueError('Setting formati noto‘g‘ri')
        await db.set_setting(uid,x['key'][:100],x['value'][:3000])
    for x in automations:
        kind=x.get('kind'); chat_id=x.get('chat_id'); cfg=x.get('config'); enabled=x.get('enabled',1)
        if kind not in ('welcome','group_announcement') or not isinstance(chat_id,int) or not isinstance(cfg,dict): continue
        if int(cfg.get('owner_id',-1)) != uid: continue
        if kind=='welcome':
            body=cfg.get('text','Xush kelibsiz, {name}!')
            if not isinstance(body,str) or len(body)>1000: continue
        else:
            body=cfg.get('text',''); interval=cfg.get('interval',0)
            if not isinstance(body,str) or not isinstance(interval,int) or interval<600 or interval>604800: continue
        if bot is None: continue
        try:
            member=await bot.get_chat_member(chat_id,uid)
            bot_member=await bot.get_chat_member(chat_id,(await bot.get_me()).id)
            if member.status not in ('administrator','creator') or bot_member.status not in ('administrator','creator'): continue
        except Exception:
            continue
        await db.execute('DELETE FROM automations WHERE user_id=? AND kind=?',(chat_id,kind))
        await db.execute('INSERT INTO automations(user_id,kind,config,enabled) VALUES(?,?,?,?)',(chat_id,kind,json.dumps(cfg,ensure_ascii=False),1 if enabled else 0))
