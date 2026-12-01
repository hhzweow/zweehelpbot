import asyncio, json, unittest
from services.backup import create_backup, restore_backup

class FakeDB:
    def __init__(self): self.templates=[]; self.settings={}; self.backups=[]; self.automations=[]
    async def all(self,sql,args=()):
        if 'FROM templates' in sql: return list(self.templates)
        if 'FROM user_settings' in sql: return [{'key':k,'value':v} for k,v in self.settings.items()]
        if 'FROM automations' in sql: return list(self.automations)
        return []
    async def execute(self,sql,args=()):
        if 'INSERT INTO backups' in sql: self.backups.append(args)
        elif 'INSERT INTO templates' in sql:
            self.templates=[x for x in self.templates if x['name']!=args[1]]; self.templates.append({'name':args[1],'body':args[2]})
    async def set_setting(self,uid,key,value): self.settings[key]=value

class BackupTests(unittest.TestCase):
    def test_template_and_settings_roundtrip(self):
        async def run():
            db=FakeDB(); db.templates=[{'name':'salom','body':'Assalomu alaykum'}]; db.settings={'lang':'uz'}
            payload=await create_backup(db,77)
            target=FakeDB(); await restore_backup(target,77,payload)
            self.assertEqual(target.templates[0]['body'],'Assalomu alaykum')
            self.assertEqual(target.settings['lang'],'uz')
        asyncio.run(run())
    def test_reject_unknown_backup_fields(self):
        async def run():
            with self.assertRaises(ValueError): await restore_backup(FakeDB(),1,json.dumps({'sessions':['secret']}))
        asyncio.run(run())

if __name__=='__main__': unittest.main()
