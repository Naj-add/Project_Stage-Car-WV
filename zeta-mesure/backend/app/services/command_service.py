from datetime import datetime

from app.models.command import Command
from app.models.command_line import CommandLine
from app.repositories.command_repository import (
    find_all_commands,
    find_command_by_id,
    find_command_lines,
    create_command,
    create_command_line,
    save_changes,
)


def get_all_commands():
    return find_all_commands()


def get_command(command_id):
    return find_command_by_id(command_id)


def get_command_lines(command_id):
    return find_command_lines(command_id)


def create_new_command(
    client_id,
    operation_type,
    lines
):
    command = Command(
        client_id=client_id,
        operation_type=operation_type,
        status="PENDING",
        created_at=datetime.now()
    )

    create_command(command)

    for line in lines:
        command_line = CommandLine(
            command_id=command.command_id,
            product_id=int(line["product_id"]),
            expected_weight=float(line["expected_weight"])
        )

        create_command_line(command_line)

    save_changes()

    return command


def update_command_status(command_id, status):
    command = find_command_by_id(command_id)

    if command is None:
        return None

    command.status = status

    save_changes()

    return command