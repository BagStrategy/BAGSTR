import click
from rich.console import Console
from .snapshot import snapshot_cmd
from .plan import plan_cmd
from .distribute import distribute_cmd

console = Console()

@click.group()
def main():
    pass

main.add_command(snapshot_cmd, name="snapshot")
main.add_command(plan_cmd, name="plan")
main.add_command(distribute_cmd, name="distribute")