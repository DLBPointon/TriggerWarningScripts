import os
import sys
import gspread
import argparse
from dotenv import dotenv_values

from google.oauth2.service_account import Credentials

"""
TODO:
- IMDB or TMDB api?
- Parse I/TMDB code into record
- Check if pre-existing
- If exists, don't parse code and check if event already exists
- else get data and enter into db
- If event already exists, print a warning and carry on
- Else parse and enter in DB
"""

# SCOPES for google sheet connection
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

def parse_args():
    parser = argparse.ArgumentParser(
        description="Bridge script to parse data from google forms and enter it into the TriggerWarning Database",
    )
    parser.add_argument("")

    return parser.parse_args()


def load_env():
    return dotenv_values(".env.development")


def connect_to_sheets(environ: dict, which_sheet: str):
    creds = Credentials.from_service_account_file(environ['SERVICE_ACCOUNT'], scopes = SCOPES)
    client=gspread.authorize(creds)

    output_sheets = environ[which_sheet]
    return client.open_by_key(str(output_sheets))


def loop_through_output(media_table_sheet) -> list:
    """
    Function loops through the list of media titles, then returns index in
    order to print the row for the title
    """
    media_titles = media_table_sheet.col_values(2)

    return [
        media_table_sheet.row_values(media_titles.index(i) + 1) for i in media_titles if media_titles.index(i) > 1
    ]


def get_input_submission(input_sheet):
    """
    Function loops through the list of imdb codes (col 3), then returns index in
    order to print the row for the code.

    if code isn't present then the script will terminate early, the code should always be present
    """
    timestamp = input_sheet.col_values(1)

    return [
        input_sheet.row_values(timestamp.index(i) + 1) for i in timestamp
    ]


def check_imdb_code_exists_in_db(input_data: list, existing_codes: list) -> bool:
    return ( True if input_data[2] in existing_codes else False )


def get_new_media_info(imdb_code: str) -> list:
    return list()


def add_new_event_to_media(imdb_code: str, event_data: list) -> list:
    return list()


def main():
    column_structure = [
        '=IMAGE(url to png)',
        'Media title',
        'Date of release',
        'MOVIE or TV_SHOW',
        'genre/s',
        'Trauma type',
        'runtime in minutes',
        'Events per mintute (sheets will calc this)',
        'Events (sheets will calc this)',
        'Percentage of movie made up of Events (sheets will calc this)',
        'Total minutes of Event in media (sheets will calc this)',
        'IMDB Code',
        'Age rating',
        'Production Companies',
        'Directors',
        'Writers'
    ]

    print("triggerwarning-scripts")
    print("----------------------")

    environ = load_env()

    input_sheet = connect_to_sheets(environ, 'INPUT_SHEETS')

    get_data = get_input_submission(input_sheet.get_worksheet(0))

    sheet = connect_to_sheets(environ, 'OUTPUT_SHEETS')

    ### Name the output worksheets
    homepage     = sheet.get_worksheet(0)
    media_table  = sheet.get_worksheet(1)
    media_events = sheet.get_worksheet(2)
    close_calls  = sheet.get_worksheet(3)
    graphs       = sheet.get_worksheet(4)
    formulas     = sheet.get_worksheet(5)

    # Gets rid of the column title and Formulae row values
    db_imdb_code_list = media_table.col_values(12)[2:]

    update_list = list() # For updating event info
    new_media_list = list() # For adding new media AND event info
    for input_entry in get_data:
        print(input_entry)
        bool_check = check_imdb_code_exists_in_db(input_entry, db_imdb_code_list)

        if bool_check:
            # if new input's parent media (imdb code) already exists in the db
            # then we only care for the event data contained within the input_entry
            # input_entry[2:] == [imdb_code, tw labels, tw timestamp, SeasonEpidode, event description]
            data_packet = ""
            data_packet = add_new_event_to_media(input_entry[2], input_entry[3:])
            update_list += data_packet
        else:
            # Now here we want to add data about the new media item using
            # imdb database
            media_dict = dict()
            media_dict["new_media"] = get_new_media_info(input_entry[2])
            media_dict["new_event"] = add_new_event_to_media(input_entry[2], input_entry[3:])


if __name__ == "__main__":
    main()
