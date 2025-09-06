#!/usr/bin/python

import json, re

from configparser import ConfigParser
import click

def escape_json_string(s :str) -> str:
    regex_replacements = [
            (re.compile(r'([^\\])\\([^\\"])'), r'\1\\\\\2'),
            #(re.compile(r',(\s*])'), r'\1'),
        ]
    for regex, replacement in regex_replacements:
        s = regex.sub(replacement, s)
    return s

@click.group(invoke_without_command=True)
@click.option(
    "-f",
    "--input-file-path",
    required=True,
    type=click.Path(dir_okay=False, exists=True),
    callback=None,
    is_eager=False,
    expose_value=True,
    help="Path to the apache json access log.",
    show_default=False,
)
def main_function(input_file_path):
    list_of_json_log_entries = [] 
    line_cnt = 0
    with open(input_file_path) as file:
        for line in file:
            line = escape_json_string(line) 
            try:
                list_of_json_log_entries.append(json.loads(line))
            except json.decoder.JSONDecodeError as e:
                print("error in json:" + str(e))
                print(line)
                print("line number: " + str(line_cnt))
                break
            line_cnt += 1
    print(str(list_of_json_log_entries[0]))
                                            

if __name__ == "__main__":
    main_function()
