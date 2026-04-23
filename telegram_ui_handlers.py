from telegram.ext import ConversationHandler


class CallbackQueryHandler:
    def __init__(self):
        self.handler_map = {}

    def add(self, _id, func):
        self.handler_map[_id] = func

        return func

    def callback_query_handler(self, update, context):
        query = update.callback_query
        query.answer()

        func = self.handler_map.get(query.data, None)

        if func:
            return func(update, context, update.callback_query.message)

        return ConversationHandler.END

    def __call__(self, *args, **kwargs):
        return self.callback_query_handler(*args, **kwargs)


callback_query_handler = CallbackQueryHandler()


def add_callback_query_handler(_id, func):
    callback_query_handler.add(_id, func)
