from .ast_nodes import StatementNode
from .errors import SemanticError , InstinctRuntimeError

class Action(StatementNode):
    arity = 0
    def __init__(self,args,line = 0):
        self.args = args
        self.line = line

    def check_arity(self,action_name):
        if(len(self.args) != self.arity):
            raise SemanticError(f"'{action_name}' espera {self.arity} argumentos, se encontraron: {len(self.args)}" , self.line)
        

    #evalua los argumentos y comprueba que todos sean numeros (seccion 2.5):
    #move, attack, consume, reproduce y wait dan error de ejecucion si reciben un texto
    def evaluate_numbers(self, state, world, creature):
        values = []
        for arg in self.args:
            value = arg.evaluate(state, world, creature)
            if not isinstance(value, int):
                raise InstinctRuntimeError("Esta acción espera números y recibió el texto " + repr(value), self.line)
            values.append(value)
        return values

    def _check_dx_dy(self,dx,dy):
        if(dx) not in (-1,0,1) or dy not in(-1,0,1):
            raise InstinctRuntimeError(f"dx/dy invalidos ({dx},{dy})", self.line)


class MoveAction(Action):
    arity = 3

    def __repr__(self):
        return f"Move({self.args!r})"

    def check_semantic(self, context):
        self.check_arity("move")
        for arg in self.args:
            arg.check_semantic(context)

    def execute(self, world, creature, state, program):
        dx,dy,speed = self.evaluate_numbers(state, world, creature)
        self._check_dx_dy(dx,dy)
        world.move_creature(creature,dx,dy,speed)
        state.pc += 1
        return True


class AttackAction(Action):
    arity = 3
    def __repr__(self):
        return f"Attack({self.args!r})"

    def check_semantic(self, context):
        self.check_arity("attack")
        for arg in self.args:
            arg.check_semantic(context)

    def execute(self, world, creature, state, program):
        dx, dy, damage = self.evaluate_numbers(state, world, creature)
        self._check_dx_dy(dx, dy)
        world.attack_at(creature, dx, dy, damage)
        state.pc += 1
        return True

class ConsumeAction(Action):
    arity = 4
    def __repr__(self):
        return f"Consume({self.args!r})"
    
    def check_semantic(self, context):
        self.check_arity("consume")
        for arg in self.args:
            arg.check_semantic(context)

    def execute(self, world, creature, state, program):
        dx, dy, damage, heal = self.evaluate_numbers(state, world, creature)
        self._check_dx_dy(dx, dy)
        world.consume_at(creature, dx, dy, damage, heal)
        state.pc += 1
        return True

class ReproduceAction(Action):
    arity = 3
    def __repr__(self):
        return f"Reproduce({self.args!r})"

    def check_semantic(self, context):
        self.check_arity("reproduce")
        for arg in self.args:
            arg.check_semantic(context)

    def execute(self, world, creature, state, program):
        dx, dy, health = self.evaluate_numbers(state, world, creature)
        self._check_dx_dy(dx, dy)
        world.reproduce(creature, dx, dy, health)
        state.pc += 1
        return True

class RoarAction(Action):
    arity = 1
    def __repr__(self):
        return f"Roar({self.args!r})"

    def check_semantic(self, context):
        self.check_arity("roar")
        for arg in self.args:
            arg.check_semantic(context)

    def execute(self, world, creature, state, program):
        (text,) = [a.evaluate(state, world, creature) for a in self.args]
        world.emit_roar(creature, text)
        state.pc += 1
        return True

class SayAction(Action):
    arity = 1
    def __repr__(self):
        return f"Say({self.args!r})"

    def check_semantic(self, context):
        self.check_arity("say")
        for arg in self.args:
            arg.check_semantic(context)

    def execute(self, world, creature, state, program):
        (text,) = [a.evaluate(state, world, creature) for a in self.args]
        world.emit_say(creature, text)
        state.pc += 1
        return False

class WaitAction(Action):
    arity = 1
    def __repr__(self):
        return f"Wait({self.args!r})"

    def check_semantic(self, context):
        self.check_arity("wait")
        for arg in self.args:
            arg.check_semantic(context)

    def execute(self, world, creature, state, program):
        (n,) = self.evaluate_numbers(state, world, creature)
        if n < 1:
            n = 1
        state.sleeping = n - 1
        state.pc += 1
        return True

class ShootAction(Action):
    arity = 4
    def __repr__(self):
        return f"Shoot({self.args!r})"
    def check_semantic(self, context):
        self.check_arity("shoot")
        for arg in self.args:
            arg.check_semantic(context)
    def execute(self, world, creature, state, program):
        dx, dy, rng, damage = self.evaluate_numbers(state, world, creature)
        self._check_dx_dy(dx, dy)
        world.attack_at(creature, dx, dy, damage)
        state.pc += 1
        return True


ACTIONS_REGISTRY = {
    "move": MoveAction,
    "attack": AttackAction,
    "consume": ConsumeAction,
    "reproduce": ReproduceAction,
    "roar": RoarAction,
    "say": SayAction,
    "wait": WaitAction,   
}
