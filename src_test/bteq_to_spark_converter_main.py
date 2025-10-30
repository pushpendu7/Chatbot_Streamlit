import sys
import re
import json
import os
import subprocess
from termcolor import colored
import shutil

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python main.py <filename.btq>")
        sys.exit(1)

    input_file = sys.argv[1]
    print("input_file:",input_file)
    try:
        #subprocess.run(["python", f"clean.py {input_file}"])
        #execfile("clean.py")
        os.system(f"python clean_v1.py {input_file}") 
        print("Cleansing of bteq file completed")
        
        first_part=input_file.split(".")
        cleaned_file=first_part[0]+"_cleaned.sql"
        converted_file=first_part[0]+".py"
        
        print("cleaned_file:",cleaned_file)
        
        os.system(f"python bteq_to_spark_converter_20240419.py {cleaned_file}")
        
        #format the code
        print("\n\n\n")
        print("converted_file:",converted_file)
        os.system(f"black {converted_file}")
        print("\n\n\n")
        
        print(colored('Pyspark Code Formatting Completed', 'green', attrs=['bold']))
        
        #Rate the code
        print("\n\n\n")
        
        os.system(f"pylint {converted_file}")
        src = "C:/BteqToSparkTransformer/input/WORK_ORDER_CSG_SERVICE_ORDER.py"
        dst = "C:/BteqToSparkTransformer/sparkOutput/WORK_ORDER_CSG_SERVICE_ORDER.py"
        shutil.copy(src, dst)
        print(colored('Pyspark Code validation completed', 'green', attrs=['bold']))

    except FileNotFoundError:
        print(f"Error: File '{input_file}' not found.")
        sys.exit(1)
