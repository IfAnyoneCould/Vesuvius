from engine.core.container import HandlerContainer
import engine.core.entity as Entity


def new_region(handlers: HandlerContainer, name=None):
    id = Entity.get_id()
    if name is None:
        handlers.region_handler.add(id)
    else:
        handlers.region_handler.add_from_name(id, name)
    return id


def remove_region(id, handlers: HandlerContainer):
    handlers.region_handler.remove(id)
