import asyncio, unittest
from datetime import datetime, timezone, timedelta
from services.plans import DURATIONS, grant_pro, expire_due

class FakeDB:
    def __init__(self): self.rows={123:{'id':123,'plan':'FREE','pro_until':None,'warned':0}}
    async def one(self,sql,args=()):
        if 'SELECT id FROM users' in sql: return {'id':args[0]} if args[0] in self.rows else None
        if 'SELECT plan' in sql: return {'plan':self.rows[args[0]]['plan']} if args[0] in self.rows else None
        return self.rows.get(args[0])
    async def execute(self,sql,args=()):
        if 'UPDATE users SET plan="PRO"' in sql:
            self.rows[args[1]]['plan']='PRO'; self.rows[args[1]]['pro_until']=args[0]; self.rows[args[1]]['warned']=0
        elif 'UPDATE users SET plan="FREE"' in sql:
            self.rows[args[0]].update(plan='FREE',pro_until=None,warned=0)
    async def all(self,sql,args=()):
        if 'SELECT id FROM users' in sql:
            now=args[0]
            return [{'id':r['id']} for r in self.rows.values() if r['plan']=='PRO' and r['pro_until'] and r['pro_until']<=now]
        return []

class CoreTests(unittest.TestCase):
    def test_plan_durations(self):
        self.assertEqual(DURATIONS['7d'],7); self.assertEqual(DURATIONS['14d'],14)
        self.assertEqual(DURATIONS['1m'],30); self.assertEqual(DURATIONS['5m'],150)
        self.assertIsNone(DURATIONS['life'])

    def test_pro_grant_and_expire(self):
        async def run():
            db=FakeDB(); until=await grant_pro(db,123,'7d')
            self.assertIsNotNone(until); self.assertEqual(db.rows[123]['plan'],'PRO')
            db.rows[123]['pro_until']='2000-01-01T00:00:00+00:00'
            expired=await expire_due(db); self.assertEqual(len(expired),1)
            self.assertEqual(db.rows[123]['plan'],'FREE')
        asyncio.run(run())

    def test_unknown_user_cannot_receive_pro(self):
        async def run():
            with self.assertRaises(ValueError): await grant_pro(FakeDB(),999,'7d')
        asyncio.run(run())

if __name__=='__main__': unittest.main()
