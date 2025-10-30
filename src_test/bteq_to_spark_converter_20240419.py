import sys
import re
from unittest import skip
from termcolor import colored
import json

identify_set_volatile_table_pattern = re.compile(r'CREATE SET VOLATILE TABLE (\w+),', re.IGNORECASE)
identify_volatile_table_pattern = re.compile(r'CREATE VOLATILE TABLE (\w+),', re.IGNORECASE)
identify_multiset_table_pattern = re.compile(r'CREATE MULTISET TABLE (\w+)', re.IGNORECASE)
identify_insert_table_pattern = re.compile(r'INSERT INTO (\w+)', re.IGNORECASE)
identify_update_table_pattern_temp = re.compile(r'UPDATE (\w+)', re.IGNORECASE)
identify_inner_select_pattern = r",\((SEL .*?)\)\s+AS\s+\w+"
identify_inner_select_pattern1 = r"WHERE.*?\(SELECT .*?\)"
join_inner_select_pattern = r"JOIN \(SELECT .*?\)"
identify_zeroifnull = re.compile(r'zeroifnull\((.*?)\)', re.IGNORECASE)
identify_timestamp = re.compile(r'timestamp\(0\)', re.IGNORECASE)
identify_timestamp_6 = re.compile(r'CURRENT_TIMESTAMP\(6\)', re.IGNORECASE)

identify_from_table_list = r'(?:FROM|JOIN)\s+(\w+)'
insertinto_table_list = r'(?:INSERT INTO)\s+(\w+)'
# identify_update_table_pattern_type_2 = re.compile(r'UPDATE\s(\w+)\sFROM\s(\w+)\s(\w+),\s\((.*?)\)\s(\w+)\sSET(.*?)\sWHERE(.*?);', re.IGNORECASE|re.DOTALL|re.MULTILINE)
# identify_update_table_pattern_type_2 = re.compile(r'UPDATE\s(\w+)\sFROM\s(\w+)\s(\w+),\s(.*?)\sSET(.*?)\sWHERE(.*?);$',re.IGNORECASE | re.DOTALL | re.MULTILINE)

identify_update_table_pattern_type_2 = re.compile(r'UPDATE\s(\w+)\sFROM\s(\w+)\s(\w+),\s(.*?)\sSET(.*?)\sWHERE(.*?);$',
                                                  re.IGNORECASE | re.DOTALL | re.MULTILINE)

# new pattern_type_2_1 to handle extra brackets
identify_update_table_pattern_type_2_1 = re.compile(
    r'UPDATE\s(\w+)\sFROM\s(\w+)\s(\w+),\s\(\s*(.*?)\s*\)\s*(\w+)\s*SET(.*?)\sWHERE\s(.*?);$',
    re.IGNORECASE | re.DOTALL | re.MULTILINE)

identify_update_table_pattern_type_3 = re.compile(
    r"UPDATE\s+(.*?)\s+FROM\s+(.*?)\s*(\w+)\s*,\s*(\w+)\s*(\w+)\s*SET\s+(.*?)\s*WHERE\s*(.*?);$",
    re.IGNORECASE | re.DOTALL | re.MULTILINE)

# identify update statement#
identify_update_table_pattern_type_1 = re.compile(r'UPDATE\s(\w+)\sFROM\s\((.*?)\)\s\w+\sSET(.*?)\sWHERE\s(.*?)$',
                                           re.IGNORECASE | re.DOTALL | re.MULTILINE)

derived_function_keywords = ['max', 'min', 'avg', 'nvl', 'coalesce', 'rank', 'dense_rank', 'row_number', 'round',
                             'case']
not_derived_function_keywords = ['BYTEINT', 'SMALLINT', 'INTEGER', 'BIGINT', 'DECIMAL', 'NUMERIC', 'FLOAT', 'CHAR',
                                 'VARCHAR', 'DATE', 'TIME', 'TIMESTAMP']


def find_derived_columns(sql_statement):
    derived_columns = []
    # pattern =r'\bAS\s+(\w+)\b'
    pattern = r'(?<=\bAS\s)(\w+)'
    matches = re.findall(pattern, sql_statement, re.IGNORECASE)
    # print("matches:",matches)
    for i in matches:
        # print("i:",i)
        if i in not_derived_function_keywords:
            # print("Not a derived column or a key word")
            dummy = "success"
        else:
            derived_columns.append(i)
    # print("Inside derived col function:",derived_columns)
    return derived_columns


def decide_source_alias_for_update(update_dict):
    for key in update_dict:
        firstKeyValue = update_dict[key]
        # print('firstKeyValue:', firstKeyValue)
        source_alias = firstKeyValue.split('.')[0]
        try:
            source_column = firstKeyValue.split('.')[1]
            print('source_alias:', source_alias)
            # print('source_column:', source_column)
        except:
            source_alias = "SRC"
            # print('source_alias:', source_alias)
        break
    return source_alias


def find_used_derived_columns(sql_statement, derived_columns):
    used_derived_columns = set()
    for column in derived_columns:
        if column in sql_statement:
            used_derived_columns.add(column)
            # print("derived:",used_derived_columns)
    return used_derived_columns


def find_word_line(text, word):
    lines = text.split("\n")
    occurrence = []
    for i, line in enumerate(lines, start=1):
        if word in line:
            occurrence.append(i)
    # print(occurrence)
    return occurrence


def replace_second_part_in_line(multiline_string, line_number, first_part, second_part):
    lines = multiline_string.split("\n")
    # modified_lines=[]
    if 0 < line_number <= len(lines):
        line_to_modify = lines[line_number - 1]
        modified_line = line_to_modify.replace(second_part, first_part.replace(',', ' ', 1))
        # print("modified_line:",modified_line)
        lines[line_number - 1] = modified_line
        # print("lines:",lines)
        # modified_lines.append(modified_line)
        modified_multiline_string = '\n'.join(lines)
        return modified_multiline_string
    else:
        # print("Invalid line number")
        dumm = 1


# split the line
def split_lines_with_as(line):
    parts = re.split(r"\bAS\b", line, flags=re.IGNORECASE | re.DOTALL)
    if len(parts) == 2:
        return parts
    else:
        return None


def return_modified_sql_statement(used_derived_columns, sql_statement):
    modified_string = sql_statement
    for check_attr in used_derived_columns:
        der_attr_line_number = find_word_line(sql_statement, check_attr)
        if len(der_attr_line_number) > 1:
            cnt = 0
            derived_flag = "True"
            for i in der_attr_line_number:
                sql_statement = modified_string
                if cnt == 0:
                    # print("Inside if and linenumber is :",i )
                    # print("leave this line")
                    identified_lines = sql_statement.split("\n")
                    # print("identified_lines:",identified_lines)
                    der_str = identified_lines[i - 1]
                    # print("string:",der_str)
                    parts = split_lines_with_as(der_str)
                    # print("Parts:",parts)
                    if parts == None:
                        continue
                    else:
                        first_part = parts[0].strip()
                        second_part = parts[1].strip()
                    cnt = cnt + 1
                    # print("first part in lower case:",first_part.lower())
                    # if first_part.lower() in (key.lower() for key in derived_function_keywords):
                    # if (key.lower() for key in derived_function_keywords) in first_part.lower():
                    for key in derived_function_keywords:
                        # print("key lower is:", key.lower())
                        # print("first_part lower:", first_part.lower())
                        # if (key.lower() for key in derived_function_keywords) in first_part.lower():
                        if key.lower() in first_part.lower():
                            # print("Its a derived column")
                            derived_flag = "True"
                            break
                        else:
                            # print("Its not a derived column")
                            derived_flag = "False"
                            # break
                else:
                    if derived_flag == "True":
                        # print("Inside else nd linenumber is :", i)
                        line_number_to_modify = i
                        # print("first_part:",first_part)
                        # print("second_part",second_part)
                        modified_string = replace_second_part_in_line(sql_statement, line_number_to_modify, first_part,
                                                                      second_part)
                        # print("modified_string:", modified_string)
                # break
        else:
            # print("Its an alias column:",check_attr)
            dummy = "success"
    # print("modified_string:", modified_string)
    return modified_string


def identify_set_volatile_table_func(inputStmt):
    match = identify_set_volatile_table_pattern.search(inputStmt)
    if match:
        table_name = match.group(1)
        # table= f"createOrReplaceTempView(\"{table_name}\")"
        return table_name
    else:
        return None


def identify_volatile_table_func(inputStmt):
    match = identify_volatile_table_pattern.search(inputStmt)
    if match:
        table_name = match.group(1)
        return table_name
    else:
        return None


def identify_multiset_table_func(inputStmt):
    match = identify_multiset_table_pattern.search(inputStmt)
    if match:
        table_name = match.group(1)
        return table_name
    else:
        return None


def identify_insert_into_table_func(inputStmt):
    match = identify_insert_table_pattern.search(inputStmt)
    if match:
        table_name = match.group(1)
        return table_name
    else:
        return None


def identify_update_table_func_temp(inputStmt):
    # match=identify_update_table_pattern.search(inputStmt)
    match = identify_update_table_pattern_temp.search(inputStmt)
    # print(inputStmt)
    if match:
        table_name = match.group(1)
        return table_name
    else:
        return None

    # Update table func to extract target,source tables


def identify_update_table_func_type_1(inputStmt):
    # print("inputStmt:",inputStmt)
    match = identify_update_table_pattern_type_1.search(inputStmt)
    if match:
        table_name = match.group(1)
        from_clause = match.group(2).strip()
        set_clause = match.group(3).strip()
        where_clause = match.group(4).strip()
        set_components = set(re.findall(r'(\w+)\s*=\s*([^,;]+)', set_clause))
        set_dictionary = {lhs.strip(): rhs.strip() for lhs, rhs in set_components}

        # where_clause_updated=where_clause.replace(target_tablename_alias,target_tablename)
        # where_clause_updated = re.sub("AND", "&", where_clause_updated, flags=re.IGNORECASE)
        # where_clause=where_clause_updated

        where_clause_updated = re.sub(rf'(?<!\w){target_tablename_alias}(?!\w)', target_tablename, where_clause)
        # print(where_clause_updated)
        where_clause = where_clause_updated

        if "&" in where_clause:
            # Split the string by "&"
            parts = where_clause.split("&")

            # Strip leading/trailing spaces and add parentheses
            parts = [f"({part.strip()})" for part in parts]

            # Join the parts back together with "&"
            where_clause_updated = " & ".join(parts)
            where_clause = where_clause_updated
        else:
            print("The string does not contain '&'.")

        return table_name, from_clause, set_clause, where_clause, set_dictionary
    else:
        return None, None, None, None, None


def identify_update_table_func_type_2(inputStmt):
    match = identify_update_table_pattern_type_2.search(inputStmt)
    print("Inside identify_update_table_func_type_2,match:", match)
    if match:
        target_tablename_alias = match.group(1)
        target_tablename = match.group(2).strip()
        from_clause = match.group(4).strip()
        # src_table_alias =match.group(5).strip()
        set_clause = match.group(5).strip()
        where_clause = match.group(6).strip()
        set_components = set(re.findall(r'(\w+)\s*=\s*([^,;]+)', set_clause))
        set_dictionary = {lhs.strip(): rhs.strip() for lhs, rhs in set_components}
        # return target_tablename_alias, target_tablename, from_clause, src_table_alias, set_clause, set_dictionary, where_clause

        for k, v in set_dictionary.items():
            set_dictionary[k] = v.replace('\n', '')

        # where_clause_updated=where_clause.replace(target_tablename_alias,target_tablename)
        where_clause_updated = re.sub(rf'(?<!\w){target_tablename_alias}(?!\w)', target_tablename, where_clause)
        # print(where_clause_updated)
        where_clause = where_clause_updated

        return target_tablename_alias, target_tablename, from_clause, set_clause, set_dictionary, where_clause
        # return target_tablename_alias,target_tablename,from_clause,src_table_alias,set_clause
    else:
        return None, None, None, None, None, None


def identify_update_table_func_type_2_1(inputStmt):
    match = identify_update_table_pattern_type_2_1.search(inputStmt)
    print("Inside identify_update_table_func_type_2_1,match:", match)
    if match:
        target_tablename_alias = match.group(1)
        target_tablename = match.group(2).strip()
        from_clause = match.group(4).strip()
        src_table_alias =match.group(5).strip()
        set_clause = match.group(6).strip()
        where_clause = match.group(7).strip()
        set_components = set(re.findall(r'(\w+)\s*=\s*([^,;]+)', set_clause))
        set_dictionary = {lhs.strip(): rhs.strip() for lhs, rhs in set_components}
        for k, v in set_dictionary.items():
            set_dictionary[k] = v.replace('\n', '')
        # return target_tablename_alias, target_tablename, from_clause, src_table_alias, set_clause, set_dictionary, where_clause

        for k, v in set_dictionary.items():
            set_dictionary[k] = v.replace('\n', '')

        # where_clause_updated=where_clause.replace(target_tablename_alias,target_tablename)
        where_clause_updated = re.sub(rf'(?<!\w){target_tablename_alias}(?!\w)', target_tablename, where_clause)
        # print(where_clause_updated)
        where_clause = where_clause_updated

        return target_tablename_alias, target_tablename, from_clause, set_clause, set_dictionary, where_clause
        # return target_tablename_alias,target_tablename,from_clause,src_table_alias,set_clause
    else:
        return None, None, None, None, None, None


def identify_update_table_func_type_3(inputStmt):
    match = identify_update_table_pattern_type_3.search(inputStmt)
    print("Inside identify_update_table_func_type_3,match:", match)
    if match:
        target_tablename_alias = match.group(1)
        print("target_tablename_alias:",target_tablename_alias)
        
        target_tablename = match.group(2).strip()
        print("target_tablename:",target_tablename)
        
        from_clause = match.group(4).strip()
        print("from_clause:",from_clause)
        
        src_table_alias = match.group(5).strip()
        print("src_table_alias:",src_table_alias)
        
        set_clause = match.group(6).strip()
        print("set_clause:",set_clause)
        
        where_clause = match.group(7).strip()
        print("where_clause:",where_clause)
        
        set_components = set(re.findall(r'(\w+)\s*=\s*([^,;]+)', set_clause))
        print("set_components:",set_components)
        
        set_dictionary = {lhs.strip(): rhs.strip() for lhs, rhs in set_components}
        print("set_dictionary:",set_dictionary)

        for k, v in set_dictionary.items():
            set_dictionary[k] = v.replace('\n', '')

        # where_clause_updated=where_clause.replace(target_tablename_alias,target_tablename)
        where_clause_updated = re.sub(rf'(?<!\w){target_tablename_alias}(?!\w)', target_tablename, where_clause)
        # print(where_clause_updated)
        where_clause = where_clause_updated

        return target_tablename_alias, target_tablename, from_clause, set_clause, set_dictionary, where_clause
        # return target_tablename_alias,target_tablename,from_clause,src_table_alias,set_clause
    else:
        return None, None, None, None, None, None


def return_converted_update_statement(target_df, source_df, set_clause, filter_cond, set_dictionary,target_tablename_alias):
    filter_cond = filter_cond.replace('=', '==')
    set_dictionary = ", ".join([f'"{k}":"{v}"' for k, v in set_dictionary.items()])
    update_json = "{" + set_dictionary + "}"
    update_dict = json.loads(update_json)
    print("update_dict:", update_dict)

    # Decide Alias for source_df
    source_alias = decide_source_alias_for_update(update_dict)

    update_cols = ""
    for col in update_dict:
        # update_cols = f'{update_cols}' + f'.withColumn("{target_df}.{col}","when({filter_cond},col({update_dict[col]})).otherWise(col({target_df}.{col})")  \\\n'

        update_cols = f'{update_cols}' + f'.withColumn("{target_df}.{col}",expr("""case when {filter_cond} Then {update_dict[col]} else {target_df}.{col} end""")) \\\n'

    # Start:Removal of last \ from withColumn#  
    removal = '\\'
    reverse_removal = removal[::-1]

    replacement = ""
    reverse_replacement = replacement[::-1]

    update_cols = update_cols[::-1].replace(reverse_removal, reverse_replacement, 1)[::-1]
    # End:Removal of last \ from withColumn#

    if target_df in target_table_list:
        print("already target table has been read,no need to read again")
        statement_0 = ""
    else:
        statement_0 = f'{target_df}=spark.read.parquet("s3://dummy-bucket/{target_df}/data/").alias("{target_df}")\n\n'
        target_table_list.append(target_df)

    if target_tablename_alias == "None":
        statement_1 = f"target_df={target_df}" + f".alias(\"{target_df}\")"

    else:
        # statement_1 = f"target_df={target_df}" + f".alias(\"{target_df}\")\n\n" + f"{target_tablename_alias}={target_df}"
        statement_1 = f"target_df={target_df}" + f".alias(\"{target_df}\")\n\n"
#add pattern clause to handle bracket 
    statement_2 = f'{source_alias}=spark.sql("""select * from ({source_df})""")' + f'.alias("{source_alias}")'
    statement_3 = f"{target_df}.join({source_alias},expr(\"\"\"{filter_cond}\"\"\"),how='left')"
    statement_4 = f"joined_df={statement_3}"
    # statement_5=f"update_df=joined_df.select('{target_df}.*')"+f"{update_cols}"
    statement_5 = f"update_df=joined_df" + f"{update_cols}"
    # statement_6=f"target_df=update_df.select('target_df.*')"
    update_statement = f"{statement_0}\n\n{statement_1}\n\n{statement_2}\n\n{statement_4}\n\n{statement_5}"
    return update_statement


def return_target_insert_statement(df_sql, df_query):
    print("Inside return_target_insert_statement func")
    print("df_sql:", df_sql)

    print("df_query:", df_query)
    identify_insert_table_pattern = re.compile(r'INSERT INTO (\w+)', re.IGNORECASE)
    identify_insert_schema = re.compile(r'NDW_ETL_WORK(\w+)', re.IGNORECASE)
    match = identify_insert_table_pattern.search(df_query)
    if match:

        target_table_name = match.group(1)
        print("target_table_name:", target_table_name)

        check_work_table_match = identify_insert_schema.search(target_table_name)

        if check_work_table_match is not None:
            # pre_check_work_table=check_work_table_match.group(0).split("_")
            # check_work_table=pre_check_work_table[0]+"_"+pre_check_work_table[1]+"_"+pre_check_work_table[2]
            # print("check_work_table:",check_work_table)
            print("Its a work table and no need to write or read the data")
            file.write(f"{df_sql} = spark.sql(\"\"\"{df_query}\"\"\")\n\n")
            # print(df_sql)
            file.write(f"{df_sql}.createOrReplaceTempView(\"{df_sql}\")\n\n")
            # print("All dataframes saved to payment_bteq.sql")

            table_list.append(df_sql)
            # print(df_sql)
            print(table_list)
            insert_statement = ""

            return insert_statement

        else:
            print("target table it is")

            # Start:Removal of last _df#
            removal = '_df'
            reverse_removal = removal[::-1]

            replacement = "_target_current_df"
            reverse_replacement = replacement[::-1]

            target_df = target_table_name[::-1].replace(reverse_removal, reverse_replacement, 1)[::-1]
            print("target_df:", target_df)
            # End:Removal of last _df from withColumn#

            if target_table_name in target_table_list:
                statement_0 = f'{target_df}={target_table_name}\n\n'

            else:
                statement_0 = f'{target_df}=spark.read.parquet("s3://dummy-bucket/{target_table_name}/data/")\n'
                target_table_list.append(target_table_name)

            statement_1 = f'{target_df}.createOrReplaceTempView("{target_df}")\n\n'
            statement_2 = f'{df_sql}_incr = spark.sql(\"\"\"{df_query}\"\"\")\n\n'
            statement_3 = f'{df_sql}_incr.createOrReplaceTempView(\"{df_sql}_incr\")\n\n'
            statement_4 = f'{df_sql}={target_df}.unionAll({df_sql}_incr)\n\n'
            statement_5 = f'{df_sql}.createOrReplaceTempView(\"{df_sql}\")'

            insert_statement = f"{statement_0}{statement_1}{statement_2}{statement_3}{statement_4}{statement_5}"

            print(insert_statement)
            # print(statement_1)
            return insert_statement
    else:
        return None


#######End of update statement function################
def spark_params():
    default_text = '''
"""
This is a converted code using Cloud Program Accelerator
"""
#import hashlib
#import base64
from pyspark.sql.types import StringType
from pyspark.sql.functions import udf, col
from pyspark.sql import SparkSession
from pyspark import StorageLevel
from pyspark.sql.functions import col, expr, when
from pyspark.sql.functions import coalesce, lit
from pyspark.sql.functions import current_timestamp,date_format

spark = SparkSession.builder.appName("bteq_to_spark").getOrCreate()
#spark.conf.set("spark.eventLog.enabled", "true")
#spark.conf.set("spark.scheduler.mode", "FAIR")
spark.conf.set("spark.memory.useLegacyMode", "false")
spark.conf.set("spark.sql.crossJoin.enabled", "true")
spark.conf.set("spark.shuffle.service.enabled", "true")
spark.conf.set("spark.eventLog.enabled", "false")
#spark.conf.set("spark.eventLog.dir", "/tmp")
spark.conf.set("spark.yarn.executor.memoryOverhead", "4096")
spark.conf.set("spark.network.timeout", "1200")
#spark.conf.set("spark.akka.timeout", "1200")
#spark.conf.set("spark.rpc.askTimeout", "1200")
#spark.conf.set("spark.rpc.lookupTimeout", "1200")
#spark.conf.set("spark.executor.heartbeatInterval", "30")
spark.conf.set("spark.rpc.numRetries", "6")
spark.conf.set("spark.task.maxFailures", "5")'''
    return default_text


def case_insensitive_search_and_replace(file_path, search_word, replace_word):
    with open(file_path, 'r') as file:
        file_contents = file.read()

        pattern = re.compile(search_word, re.DOTALL | re.IGNORECASE)
        updated_contents = re.sub(pattern, replace_word, file_contents)

    with open(file_path, 'w') as file:
        file.write(updated_contents)


def current_timestamp_search_and_replace(file_path, search_word, replace_word):
    with open(file_path, 'r') as file:
        file_contents = file.read()

        pattern = re.compile(search_word, re.DOTALL | re.IGNORECASE)
        updated_contents = re.sub(pattern, replace_word, file_contents)

    with open(file_path, 'w') as file:
        file.write(updated_contents)

    # Check if the correct number of command-line arguments is provided


if len(sys.argv) != 2:
    print("Usage: python script.py <file_name>")
    sys.exit(1)

# Get the file name from command-line argument
file_name = sys.argv[1]
first_part = file_name.rsplit("_", 1)
output_filename = first_part[0] + ".py"

# Reading queries from the file
with open(file_name, "r") as file:
    content = file.read()

# Define regular expressions for matching INSERT INTO, SELECT FROM, SELECT, and DROP statements
# insert_select_pattern = r"(INSERT INTO .*? SELECT .*?;)"
# insert_multi_select_pattern = r"(INSERT INTO.*? SELECT .*?;)"
create_set_volatile_pattern = r"(CREATE SET VOLATILE TABLE.*?;)"
create_volatile_pattern = r"(CREATE VOLATILE TABLE.*?;)"
create_multiset_pattern = r"(CREATE MULTISET TABLE.*?;)"
insert_multi_select_pattern = r"(INSERT INTO.*?;)"
update_pattern = r"(UPDATE.*?;)"

# sel_pattern = r"(SEL .*?;)"
# select_pattern = r"(SELECT.*?;)"
# select_from_pattern = r"(SELECT .*? FROM \(SELECT.*?\) ;)"
# drop_pattern = r"(DROP .*?;)"


# Find all INSERT INTO SELECT, SELECT FROM, SELECT, and DROP statements in the content
# matches = re.findall(insert_multi_select_pattern +'|'+sel_pattern+'|'+select_pattern, content, re.DOTALL)
matches = re.findall(
    insert_multi_select_pattern + '|' + create_set_volatile_pattern + '|' + create_volatile_pattern + '|' + create_multiset_pattern + '|' + update_pattern,
    content, re.DOTALL)

# Initialize counter for dataframe name
counter = 0

# Create a list to store dataframes
dataframes = []

# Add INSERT INTO, SELECT, and DROP statements to the list of dataframes
for search in matches:
    for stmt in search:
        if stmt:
            stmt = re.sub(r'\bSEL\b', 'SELECT', stmt)
            set_volatile_table = identify_set_volatile_table_func(stmt)
            # print("set_volatile_table:",set_volatile_table)

            volatile_table = identify_volatile_table_func(stmt)
            # print("volatile_table:",volatile_table)

            multiset_table = identify_multiset_table_func(stmt)
            # print("multiset_table:",multiset_table)

            insert_table = identify_insert_into_table_func(stmt)
            # print("insert_table:",insert_table)

            update_table = identify_update_table_func_temp(stmt)
            # print("update:",update_table)

            counter += 1

            if set_volatile_table:
                # dataframes.append({set_volatile_table+"_df" + str(counter): stmt})
                dataframes.append({set_volatile_table + "_df": stmt})

            if volatile_table:
                # dataframes.append({volatile_table+"_df" + str(counter): stmt})
                dataframes.append({volatile_table + "_df": stmt})

            if multiset_table:
                # dataframes.append({multiset_table+"_df" + str(counter): stmt})
                dataframes.append({multiset_table: stmt})

            if insert_table:
                # dataframes.append({insert_table+"_df" + str(counter): stmt})
                dataframes.append({insert_table: stmt})
            if update_table:
                # print("Inside Update table:",counter)
                # dataframes.append({update_table+"_df" + str(counter): stmt})
                dataframes.append({update_table: stmt})
            # Write dataframes to a text file
spark_param_flag = "True"

# matches_tablename=re.finditer(identify_from_table_list,content,re.MULTILINE)
# matches_tablename_info=[]

# for i in matches_tablename:
# table_name=i.group(1)

# spark_df=f"{table_name}_df=spark.read.parquet(\"s3://dummy-path/\")"
# spark_table=f"{table_name}_df={table_name}_df.createOrReplaceTempView(\"{table_name}_df\")"

search_word_1 = r"(CREATE SET VOLATILE TABLE.*?AS)"
search_word_2 = r"(CREATE VOLATILE TABLE.*?AS)"
search_word_3 = r"(CREATE MULTISET TABLE.*?AS)"
search_word_4 = r"(INSERT INTO.*?.\))"
# search_word_4 = r"(INSERT INTO.*?.\)"
search_word_5 = "None"
search_word_6 = "CURRENT_TIMESTAMP(6)"
search_word_7 = "INTERVAL '1' SECOND"

replace_word = ''
replace_search_word_6 = "date_format(current_timestamp(),\"yyyy-MM-dd HH:mm:ss.SSSSSS\")"
replace_search_word_7 = "INTERVAL '00:00:01' HOUR TO SECOND"

table_list = []
insert_into_list = []
target_table_list = []

z = 0
update_flag = "N"

with open(output_filename, "w") as file:
    for df in dataframes:
        for df_sql, df_query in df.items():
            z = z + 1
            print("z:", z)
            print("df_query", df_query)
            # df_query = df_query.replace(';', '')
            df_query = re.sub(identify_zeroifnull, r'coalesce(\1),0', df_query)
            df_query = re.sub(identify_timestamp, r'timestamp', df_query)
            # df_query = re.sub(identify_timestamp_6, r'date_format(current_timestamp(),"yyyy-MM-dd HH:mm:ss.SSSSSS")', df_query)
            # df_query=df_query.rstrip(';')
            derived_columns = find_derived_columns(df_query)
            used_derived_columns = find_used_derived_columns(df_query, derived_columns)
            replace_query = return_modified_sql_statement(used_derived_columns, df_query)
            new_query = df_query
            df_query = new_query.replace(df_query, replace_query)
            check_endingWithdf = re.findall(identify_from_table_list, df_query, re.MULTILINE)
            # print("df_query:",df_query)

            if df_sql == "df_sql_1":
                # print("Inside if")
                temp_vw_sql = ""
                file.write(f"{df_sql} = spark.sql(\"\"\"{df_query}\"\"\");\n\n")
                # tablename=convert_create_set_volatile_table(content)
                # file.write(tablename)
                file.write(f"\n\n{df_sql}.createOrReplaceTempView(\"{df_sql}\")\n\n")

            else:

                # print("Inside else")
                if spark_param_flag == "True":
                    params = spark_params()
                    file.write(f"{params}\n\n")
                    spark_param_flag = "False"

                # identify the tablenames after from clause and join clause
                matches_tablename = re.finditer(identify_from_table_list, df_query, re.MULTILINE)
                matches_insert_tables = re.finditer(insertinto_table_list, df_query, re.MULTILINE)
                for i in matches_tablename:

                    table_name = i.group(1)
                    if table_name in table_list:
                        print("tablename already exist:", table_name)
                        dummy = "success"

                    else:
                        print("New Table identified,create it", table_name)
                        table_list.append(table_name)
                        file.write(f"{table_name}=spark.read.parquet(\"s3://dummy-path/\")\n")
                        file.write(f"{table_name}.createOrReplaceTempView(\"{table_name}\")\n\n")

                check_if_update_statement = identify_update_table_func_temp(df_query)
                print("check_if_update_statement:", check_if_update_statement)

                if check_if_update_statement is not None:

                    match_1 = identify_update_table_pattern_type_1.search(df_query)
                    match_2_1 = identify_update_table_pattern_type_2_1.search(df_query)
                    match_2 = identify_update_table_pattern_type_2.search(df_query)
                    match_3 = identify_update_table_pattern_type_3.search(df_query)

                    if match_1 is not None :
                        print("Inside match_1")
                        target_df, source_df, set_clause, where_clause, set_dictionary = identify_update_table_func_type_1(df_query)
                        
                    elif match_2_1 is not None :
                        print("Inside match_2_1")
                        target_tablename_alias, target_df, source_df, set_clause, set_dictionary, where_clause = identify_update_table_func_type_2_1(df_query)
                        
                    elif match_2 is not None :
                        print("Inside match_2")
                        target_tablename_alias, target_df, source_df, set_clause, set_dictionary, where_clause = identify_update_table_func_type_2(df_query)

                    elif match_3 is not None :
                        print("Inside match_3")
                        target_tablename_alias, target_df, source_df, set_clause, set_dictionary, where_clause = identify_update_table_func_type_3(df_query)
                    else :
                        print("Not an update statement")

                    print("target_tablename_alias:", target_tablename_alias)
                    print("target_df:", target_df)
                    print("source_df:", source_df)
                    # print("src_table_alias:",src_table_alias)
                    print("set_clause:", set_clause)
                    print("set_dictionary:", set_dictionary)
                    print("where_clause:", where_clause)

                    update_sql = return_converted_update_statement(target_df, source_df, set_clause, where_clause,set_dictionary, target_tablename_alias)
                    print("update_sql:", update_sql)
                    # update_sql=f"update_df=joined_df.select('{target_df}.*')

                    update_sql = update_sql.replace(';', '')

                    update_sql_formated = re.sub(identify_timestamp_6,
                                                 r'date_format(current_timestamp(),"yyyy-MM-dd HH:mm:ss.SSSSSS")',
                                                 update_sql)
                    # update_sql = update_sql.replace('CURRENT_TIMESTAMP\(6\)', 'date_format\(current_timestamp\(\),"yyyy-MM-dd HH:mm:ss.SSSSSS")')

                    # update_sql = re.sub(identify_timestamp_6, r'date_format(current_timestamp(),"yyyy-MM-dd HH:mm:ss.SSSSSS")', update_sql)
                    file.write(f"{update_sql_formated}\n\n")
                    update_flag = "Y"
                    write_str = f"{target_df}=update_df.select('{target_df}.*')"
                    write_str_1 = f'{target_df}.createOrReplaceTempView(\"{target_df}\")'
                    file.write(f"{write_str}\n\n")
                    file.write(f"{write_str_1}\n\n")

                else:

                    check_if_insert_statement = identify_insert_into_table_func(df_query)

                    if check_if_insert_statement is not None:
                        insert_statement_ret = return_target_insert_statement(df_sql, df_query)

                        insert_statement_ret_formated = re.sub(identify_timestamp_6,
                                                               r'date_format(current_timestamp(),"yyyy-MM-dd HH:mm:ss.SSSSSS")',
                                                               insert_statement_ret)
                        file.write(f"{insert_statement_ret_formated}\n\n")
                    else:

                        temp_vw_sql = ""
                        df_sql_formated = re.sub(identify_timestamp_6,
                                                 r'date_format(current_timestamp(),"yyyy-MM-dd HH:mm:ss.SSSSSS")',
                                                 df_query)

                        file.write(f"{df_sql} = spark.sql(\"\"\"{df_sql_formated}\"\"\");\n\n")
                        # print(df_sql)
                        file.write(f"{df_sql}.createOrReplaceTempView(\"{df_sql}\")\n\n")
                        # print("All dataframes saved to payment_bteq.sql")

                        table_list.append(df_sql)
                        # print(df_sql)
                        print(table_list)

    # final_table = table_list[-1]
    # print("final_table:",final_table)

    if update_flag == "Y":
        write_str = f"{target_df}=update_df.select('{target_df}.*')"
        write_str_1 = f'{target_df}.createOrReplaceTempView(\"{target_df}\")'
        # file.write(f"{write_str}\n\n")
        # file.write(f"{write_str_1}\n\n")

        # file.write(f"{target_df}.write.mode(\"overwrite\").parquet(s3\"//dummy-path/{target_df}/data/\")\n\n")
        print("inside update flag Y")

    else:
        dummy = "do nothing"
        # file.write(f"{final_table}.write.mode(\"overwrite\").parquet(s3\"//dummy-path/data/\")\n\n")

# start writing the target tables

with open(output_filename, "a") as file:
    for final_table_list in set(target_table_list):
        print("final_table_list:", final_table_list)
        file.write(
            f"{final_table_list}.write.mode(\"overwrite\").parquet(\"s3://dummy-path/{final_table_list}/data/\")\n\n")

file_path = output_filename

case_insensitive_search_and_replace(file_path, search_word_1, replace_word)
case_insensitive_search_and_replace(file_path, search_word_2, replace_word)
case_insensitive_search_and_replace(file_path, search_word_3, replace_word)
case_insensitive_search_and_replace(file_path, search_word_4, replace_word)
case_insensitive_search_and_replace(file_path, search_word_5, replace_word)
# current_timestamp_search_and_replace(file_path, identify_timestamp_6, replace_search_word_6)
print("Going to call for timestamp 6 replacement")
current_timestamp_search_and_replace(file_path, search_word_7, replace_search_word_7)
case_insensitive_search_and_replace(file_path, '\);"""', ')"""')
case_insensitive_search_and_replace(file_path, '"""\(', '"""')
case_insensitive_search_and_replace(file_path, '"""\n\(', '"""')
case_insensitive_search_and_replace(file_path, ';"""', '"""')
case_insensitive_search_and_replace(file_path, '\(SRC=', 'SRC=')
case_insensitive_search_and_replace(file_path, '\(\(SRC,', '(SRC,')
case_insensitive_search_and_replace(file_path, '\(\( SELECT', '( SELECT')
case_insensitive_search_and_replace(file_path, '\)"""\);', ')""")')

# df_query = re.sub(identify_timestamp_6, r'date_format(current_timestamp(),"yyyy-MM-dd HH:mm:ss.SSSSSS")', df_query)

print(colored('Bteq Converted successfully', 'green', attrs=['bold']))
