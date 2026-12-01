class ServicesMiddleware:
    def __init__(self, db, ai, account_manager):
        self.db, self.ai, self.account_manager = db, ai, account_manager
    async def __call__(self, handler, event, data):
        data['db'] = self.db
        data['ai'] = self.ai
        data['account_manager'] = self.account_manager
        return await handler(event, data)
