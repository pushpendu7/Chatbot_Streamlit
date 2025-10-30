from ast import pattern
import sys
import re

def clean_sql_source(sql_source):
    # Regular expression pattern to match /* ... */ comments spanning multiple lines
    multi_line_pattern = r"/\*.*?\*/"
    # Regular expression pattern to match single line -- comments
    single_line_pattern = r"--.*?$"
    # Remove multi-line comments
    cleaned_query = re.sub(multi_line_pattern, "", sql_source, flags=re.DOTALL)
    # Remove single line comments
    cleaned_query = re.sub(single_line_pattern, "", cleaned_query, flags=re.MULTILINE)
    #Remove entire line starts with . and endswith ; Modified the line to remove anything
    cleaned_query=re.sub(r'^\..*?$','',cleaned_query,flags=re.MULTILINE)
    #cleaned_query=re.sub(r'^\..*?;$','',cleaned_query,flags=re.MULTILINE)

    #Remove line that start with "COLLECT endswith ;"
    cleaned_query=re.sub(r'COLLECT.*?;','',cleaned_query,flags=re.DOTALL)
    cleaned_query=re.sub(r'^\s*ET;.*?$','',cleaned_query,flags=re.MULTILINE)
    cleaned_query=re.sub(r'^\s*BT;.*?$','',cleaned_query,flags=re.MULTILINE)
    # Added 04012024 Version
    cleaned_query=re.sub(r'^\s*#.*?$','',cleaned_query,flags=re.MULTILINE)
    cleaned_query=re.sub(r'^\s*SELECT.*?;','',cleaned_query,flags=re.MULTILINE)
    cleaned_query=re.sub(r'^\s*SEL.*?;','',cleaned_query,flags=re.MULTILINE)
    # Added 04012024 Version
    cleaned_query=re.sub(r'^(CREATE MULTISET TABLE.*?)(\$.*?\.)',r'\1\2',cleaned_query,flags=re.MULTILINE)
    cleaned_query=re.sub(r'^(INSERT INTO.*?)(\$.*?\.)',r'\1\2',cleaned_query,flags=re.MULTILINE)
    cleaned_query=re.sub(r'DROP TABLE.*?;','',cleaned_query,flags=re.DOTALL)
    cleaned_query=re.sub(r'DROP STATISTICS.*?;','',cleaned_query,flags=re.DOTALL)
    cleaned_query=re.sub(r'DELETE FROM.*?;','',cleaned_query,flags=re.DOTALL)
    ##added new line
    #cleaned_query=re.sub(r'(;)\s*\n\s*(?![(\n])',r'\1 ',cleaned_query,flags=re.MULTILINE)
    ##this
    #Commented 04012024
    #cleaned_query=re.sub(r'SELECT.*?;','',cleaned_query,flags=re.MULTILINE)
    #cleaned_query=re.sub(r'SEL.*?;','',cleaned_query,flags=re.MULTILINE)# Added Apr2024
    #Commented 04012024
    
    #to bring to the above line start
    cleaned_query=re.sub(r'(FROM|JOIN)\s*\n\s*\$',r'\1 $',cleaned_query,flags=re.MULTILINE)
    cleaned_query=re.sub(r'(JOIN)\s*\n\s*(?![(\n])',r'\1 ',cleaned_query,flags=re.MULTILINE)
    #end
    #Added to move up 04012024
    cleaned_query=re.sub(r'(FROM|JOIN|INSERT INTO|UPDATE)\s*\n\s*',r'\1 ',cleaned_query,flags=re.MULTILINE)
    #End to move up 04012024


    #replace schema with paramaterized value
    
    cleaned_query=cleaned_query.replace("WRK2_DB","NDW_ETL_WORK")
    cleaned_query=cleaned_query.replace("TBLS_DB","NDW_JRNL_TABLES")

    #cleaned_query=re.sub(r'\${\w+}\.\{?(\w+)\}?',r'\1',cleaned_query,flags=re.DOTALL)
    cleaned_query=re.sub(r'\${(\w+)}\.\${(\w+)}',r'\1_\2_df',cleaned_query,flags=re.DOTALL)
    #COMMENTED TO PULL UPDATE
    #cleaned_query=re.sub(r'\${\w+}\.(\w+)',r'\1_df',cleaned_query,flags=re.DOTALL)
    

    
    cleaned_query=re.sub(r'(?<!UPDATE\s)\${(\w+)}\.(\w+)',r'\1_\2_df',cleaned_query,flags=re.DOTALL) 
    #cleaned_query=re.sub(r'(?<!UPDATE\s)(\w+)\.(\w+)',r'\1_\2_df',cleaned_query,flags=re.DOTALL) #Added April2024 to pull non dollar pattern
    cleaned_query=re.sub(r'(UPDATE\s)\${(\w+)}\.(\w+)',r'UPDATE \2_\3_df',cleaned_query,flags=re.DOTALL)
    
    #Added To include insert and From on 04012024
    cleaned_query=re.sub(r'(INSERT INTO\s)(\w+)\.(\w+)',r'INSERT INTO \2_\3_df',cleaned_query,flags=re.DOTALL)
    cleaned_query=re.sub(r'(FROM\s)(\w+)\.(\w+)',r'FROM \2_\3_df',cleaned_query,flags=re.DOTALL)
    #End To include insert and From on 04012024

    #cleaned_query=re.sub(r'FROM.{\w+}\.{\w+}',r'FROM \2',cleaned_query,flags=re.MULTILINE)
    #cleaned_query=re.sub(r'\${[^.]*}\.(\w+)',r'\1 ',cleaned_query,flags=re.MULTILINE)
    #Remove empty lines betwwen ()
    #cleaned_query=re.sub(r'\s*\n\s*\)','()',cleaned_query,flags=re.MULTILINE)
    # Remove with data contain section
    cleaned_query=re.sub(r'WITH DATA.*?;',';',cleaned_query,flags=re.DOTALL)
    #cleaned_query=re.sub(r'FROM\s.*?\.','FROM ',cleaned_query,flags=re.MULTILINE) #commneted this on 04012024
    cleaned_query=re.sub(r'FROM\s(\w+)',r'FROM \1_df',cleaned_query,flags=re.MULTILINE)
    cleaned_query=re.sub(r'\bJOIN\b\s(\w+)',r'JOIN \1_df',cleaned_query,flags=re.MULTILINE)
    
    
    cleaned_query_lines=[]
    for line in cleaned_query.split('\n'):
        if line.strip() or line.endswith(';') :
            cleaned_query_lines.append(line)
    cleaned_query='\n'.join(cleaned_query_lines)        
    # Split the cleaned query into individual queries based on semicolon ;
    cleaned_queries = cleaned_query.split(';')
    # Remove any empty queries
    cleaned_queries = [query.strip() + ';' for query in cleaned_queries if query.strip()]
    # Join the cleaned queries with two newline characters
    cleaned_queries = '\n\n'.join(cleaned_queries)
    return cleaned_queries

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python script_name.py input_file.sql")
        sys.exit(1)
   
    input_file = sys.argv[1]
    try:
        with open(input_file, "r") as file:
            sql_source = file.read()
    except FileNotFoundError:
        print(f"Error: File '{input_file}' not found.")
        sys.exit(1)
   
    cleaned_sql = clean_sql_source(sql_source)

    # Save cleaned queries to a .sql file
    #output_file = "cleaned_queries.sql"
    first_part=input_file.split(".")
    output_clean_filename=first_part[0]+"_cleaned.sql"
    
    with open(output_clean_filename, "w") as file:
        cleaned_sql=cleaned_sql.replace("_df_df","_df") 
        #cleaned_sql=subprocess.check_output(['python','newextract.py',cleaned_sql])
        file.write(cleaned_sql)

    print(f"Cleaned SQL queries saved to {output_clean_filename}")