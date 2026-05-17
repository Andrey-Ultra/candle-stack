from datetime import datetime
from rich.console import Console
from rich.table import Table

from .interval import Interval
from .updater import update

from . import data_sql, interval, tinkoff_data_api

console = Console()

def console_input():
    console.print()
    choice = console.input("[bold green]>[/bold green] ").split()
    console.print()

    return choice


def show_all_instruments():
    console.print("All Instruments:")
    instruments = data_sql.Instrument.get_all_instruments()
    for inst in instruments:
        first_cndl = data_sql.CandleDB.get_first_candle(inst.id)
        last_cndl = data_sql.CandleDB.get_last_candle(inst.id)

        if first_cndl is None or last_cndl is None:
            console.print("ID =", str(inst.id), '"'+inst.name+'"', inst.figi)
        else:
            console.print("ID =", str(inst.id), '"'+inst.name+'"', inst.figi,
                          first_cndl.time, "->", last_cndl.time
                          )


def show_delete_instrument():
    show_all_instruments()
    console.print()
    console.print("Delete Instrument by ID | "+'"all"'+" to delete all instruments:")
    choice = console_input()
    if choice[0] == "q":
        return

    if choice[0] == "all":
        data_sql.Instrument.delete_all()
    else:
        data_sql.Instrument.delete_instrument(int(choice[0]))



def show_update_instrument():
    show_all_instruments()
    console.print()
    console.print("Command formate <ID | " +'"all"' + "> and <YYYY-MM-DD | nothing>, ")
    console.print("example: "+'"15 2020-01-01"')
    choice = console_input()
    if choice[0] == "q":
        return


    id = choice[0]
    dt = None
    if len(choice) > 1:
        dt = datetime.fromisoformat(choice[1])

    if id == "all":
        instruments = data_sql.Instrument.get_all_instruments()
        for inst in instruments:
            id = int(inst.id)
            update(id, dt, console)
    else:
        update(int(id), dt, console)


def show_add_instrument():
    console.print("Command format <ticker> and interval: <5m | 15m | h | d> and update date <YYYY-MM-DD | nothing>")
    console.print("example: " + 'SBER 5m 2020-01-02')

    choice = console_input()
    if choice[0] == "q":
        return

    ticker = choice[0]

    inter = None
    match choice[1]:
        case "5m":
            inter = Interval.MIN_5
        case "15m":
            inter = Interval.MIN_15
        case "h":
            inter = Interval.HOUR_1
        case "d":
            inter = Interval.DAY_1
        case _:
            console.print("[red]Unknown command[/red]")
            return

    console.print(f"[dim]Looking up ticker {ticker}...[/dim]")
    info = tinkoff_data_api.get_info(ticker)
    if info is None:
        console.print(f"[red]Ticker {ticker} not found[/red]")
        return

    figi = info.figi
    console.print(f"[dim]Found: {info.name}, figi={figi}[/dim]")

    dt = None
    if len(choice) > 2:
        dt = datetime.fromisoformat(choice[2])

    inst = data_sql.Instrument.add_instrument(name=ticker, figi=figi, interval=inter)

    if dt:
        update(inst.id, dt, console)



def show_menu():
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column(style="bold yellow")
    table.add_column(style="white")

    table.add_row("[0]", "Show All instruments")
    table.add_row("[1]", "Add instrument")
    table.add_row("[2]", "Update instrument")
    table.add_row("[3]", "Delete instrument")
    table.add_row("\\[q]", "Quit")

    while True:
        console.print()
        console.print(table)

        choice = console_input()[0]

        match choice:
            case "0":
                show_all_instruments()
            case "1":
                show_add_instrument()
            case "2":
                show_update_instrument()
            case "3":
                show_delete_instrument()
            case "q":
                console.print("[dim]Exit[/dim]")
                return
            case _:
                console.print("[red]Unknown command[/red]")

def main():
    console.print("\n[bold cyan]╔══════════════════════════════╗[/bold cyan]")
    console.print("[bold cyan]║       Candle Database        ║[/bold cyan]")
    console.print("[bold cyan]╚══════════════════════════════╝[/bold cyan]\n")

    show_menu()


if __name__ == "__main__":
    data_sql.initialize()
    main()