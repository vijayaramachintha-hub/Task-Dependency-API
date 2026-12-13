
def has_cycle(db, task_id, depends_on_id):

    visited = set()

    def check(current_id):

        if current_id == task_id:
            return True

        if current_id in visited:
            return False

        visited.add(current_id)

        dependencies = db.query(Dependency).filter(
            Dependency.task_id == current_id
        ).all()

        for dependency in dependencies:
            if check(dependency.depends_on_id):
                return True

        return False

    from models import Dependency

    return check(depends_on_id)
