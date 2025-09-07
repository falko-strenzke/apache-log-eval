#!/usr/bin/python

import json, re
from datetime import datetime

from configparser import ConfigParser
import click

def escape_json_string(s :str) -> str:
    regex_replacements = [
            #(re.compile(r'([^\\])\\([^\\"])'), r'\1\\\\\2'),
            (re.compile(r'([^\\])\\([x])'), r'\1\\\\\2'),
        ]
    for regex, replacement in regex_replacements:
        s = regex.sub(replacement, s)
    return s


def make_buckets_ms_byte(list_of_entry_dict, path_prefix :str ):
    dict_of_buckets_ms_per_byte = {}
    current_date = None
    current_sum = 0 
    current_count = 0
    for d in list_of_entry_dict:
        if d["url"].startswith(path_prefix):
            time_str = d["time"]
            time_obj : datetime = datetime.strptime(time_str, "%Y-%m-%dT%H:%M:%S%z")
            if current_date is not None and current_date > time_obj.date():
                raise Exception("ordering of time entries is invalid. This entry follows a newer one: " + str(d))
            if current_date is None:
                current_date = time_obj.date()

            if current_date < time_obj.date():
                dict_of_buckets_ms_per_byte[current_date] = current_sum / current_count
                current_date = time_obj.date()
                current_sum = 0
                current_count = 0
            bytes_sent = int(d["bytes_sent"]) if int(d["bytes_sent"]) > 0 else 1
            current_sum += int(d["response_time_microseconds"])/bytes_sent
            current_count += 1
    return dict_of_buckets_ms_per_byte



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
@click.option(
    "-p",
    "--url-path-prefix",
    required=True,
    type=click.STRING,
    callback=None,
    is_eager=False,
    expose_value=True,
    help="Prefix of the URL path to posititely filter the accesses.",
    show_default=False,
)
def main_function(input_file_path, url_path_prefix):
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
    dict_of_buckets_ms_per_byte = make_buckets_ms_byte(list_of_json_log_entries, url_path_prefix)
    print(str(dict_of_buckets_ms_per_byte))
                                            

if __name__ == "__main__":
    main_function()
