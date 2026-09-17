from app.db.database import db
from app.models.command import Command
from app.models.command_line import CommandLine


def find_all_commands():
    return Command.query.order_by(Command.command_id.desc()).all()


def find_command_by_id(command_id):
    return Command.query.filter_by(command_id=command_id).first()


def find_command_lines(command_id):
    return (
        CommandLine.query
        .filter_by(command_id=command_id)
        .order_by(CommandLine.command_line_id)
        .all()
    )


def create_command(command):
    db.session.add(command)
    db.session.flush()
    return command


def create_command_line(command_line):
    db.session.add(command_line)
    return command_line


def save_changes():
    db.session.commit()


def delete_command_lines(command_id):
    CommandLine.query.filter_by(command_id=command_id).delete()