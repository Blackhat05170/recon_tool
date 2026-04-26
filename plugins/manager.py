class PluginManager:
    def __init__(self):
        self.plugins = {}

    def register(self, plugin):
        self.plugins[plugin.name] = plugin

    def get(self, name):
        return self.plugins[name]

    async def run(self, name, data, context=None):
        return await self.plugins[name].run(data, context=context)
