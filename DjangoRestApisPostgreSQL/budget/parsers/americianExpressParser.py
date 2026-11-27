import sys
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
import logging
from datetime import datetime
import sys
import os  
import datetime
import pandas as pd
from config import DATA_DIR, MODEL_DATE,  MODEL_AMOUNT,  MODEL_DESCRIPTION,  MODEL_ORIGIN

import logging as log
logging.basicConfig(format='%(message)s', level=logging.INFO)

from pathlib import Path




def convertFile(fileName="americanExpressStatements/Summary.xls"):
    # Decide output filename
    fileName2 = fileName
    if fileName.endswith(".xls"):
        fileName2 = fileName.replace(".xls", ".xlsx")
        
        # Convert to .xlsx using pandas
        df = pd.read_excel(fileName, engine="xlrd")
        df.to_excel(fileName2, index=False, engine="openpyxl")

    # Load the .xlsx workbook
    wb = load_workbook(fileName2, data_only=True)
    ws = wb.active

    return ws, fileName2

def findOffsetAndEnd(ws):
    offSetValue="Date"
    offSetRow=-1
    row =1
    maxRow =-1
    trackStart =False         
    while (True):
        char = get_column_letter(1)
        value = ws[char +str(row)].value
        log.debug(f"value  {value} at {char +str(row)}")
       
        if(offSetValue == value):
            offSetRow=row+1
            log.debug(f"offset {offSetRow}")
            trackStart =True
        if(trackStart and None == value):
            maxRow=row
            log.debug(f"offset {offSetRow} maxRow={maxRow} ")
            return offSetRow, maxRow
        
        row +=1
def findDescription(ws,row):
    offSetValue="Description"
    col=1       
    while (True):
        char = get_column_letter(col)
        value = ws[char +str(row-1)].value
        log.debug(f"value  {value} at {char +str(row)}")
       
        if(offSetValue == value):
            offSetRow=row+1
            log.debug(f"Description {col}")
            return col
           
     
        col +=1

 

def findColRows(ws,offSetRow):
    maxCol = 1
    while (True):
        char = get_column_letter(maxCol)
        value = ws[char +str(offSetRow)].value
        log.debug(value)
        if(None == value):

            log.debug(maxCol)
            return maxCol
        maxCol+=1

def printEveryLine(ws):
    offSetRow, maxRow=findOffsetAndEnd(ws)
    for row in  range (offSetRow,maxRow):
        for col in range (1,findColRows(ws,offSetRow)):
            char = get_column_letter(col)
            value= ws[char +str(row)].value
            log.info(f"value  {value} at {char +str(row)}")
        log.info("")

def populateData(ws):
    offSetRow, maxRow=findOffsetAndEnd(ws)
    data=[]
    transactonDescriptCol= findDescription(ws,offSetRow)
    for row in  range (offSetRow,maxRow):
        row = createRow(row,ws,transactonDescriptCol)
        if(not(row is None)):
            data.append(row)
            log.debug("")

    #convert to dataframe
    df = convertToModels(pd.DataFrame.from_dict(data)) 
    df[MODEL_DATE] = pd.to_datetime(df[MODEL_DATE])
    log.debug(df)
    df = df[df[MODEL_AMOUNT] < 0]
  

    return df

#must be '%Y-%m-%d' to save in datbase
def convertDate(date="11 Jan 2022"):
    return datetime.datetime.strptime(date.replace(".", ""), '%d %b %Y').strftime('%Y-%m-%d')


def createRow(row,ws,transactonDescriptCol) :
    transactonDateCol=1
    amountCol=5


    PAYEMENT = "P"
    SPEND = "S"
    transactonDateCol = get_column_letter(transactonDateCol)
    transactonDescriptLetter = get_column_letter(transactonDescriptCol)
    amountCol = get_column_letter(amountCol)
        

    log.debug("")
 
    transactonDate = ws[ transactonDateCol +str(row)].value
    transactonDescript = ws[transactonDescriptLetter +str(row)].value

    amount= ws[amountCol +str(row)].value

    if(amount is None):
        return None
  
    bankAction = PAYEMENT if "-"  in amount else SPEND
    if( "-"  in amount):
        amount = amount.replace("-", "")
    else:
        amount = "-"+amount
        
    amount = amount.replace("$", "").replace(",", "").strip()
    amount = float(amount.split()[0])

  
    if(transactonDescript is not None):
        row = {
        "Date":convertDate(transactonDate),
        "Description":transactonDescript,
        "Amount":amount    }
        log.debug(row)
        return row

    return None
# xls is americianEpress
def canParse(full_path):
    return "Summary"  in full_path or "activity" in full_path

def parseByMonth(name=""):
    
    df = parse(name)

    expense_by_month_year = df.groupby([df[MODEL_DATE].dt.year, df[MODEL_DATE].dt.month])[MODEL_AMOUNT].sum()

    # print the aggregated income by month and year
    log.info(expense_by_month_year)

def parseByYear(name=""):
    
    df = parse(name)

   # group the data by month and year, and sum the income
    expense_by_year = df.groupby([df[MODEL_DATE].dt.year])[MODEL_AMOUNT].sum()

    # print the aggregated income by month and year
    log.info(expense_by_year)

def convertToModels(df):
 
    new_df = df.loc[:, [MODEL_DATE,MODEL_DESCRIPTION, MODEL_AMOUNT]]

    #basic model 
    #Date  #Description #Amount
    new_df.columns = [MODEL_DATE,MODEL_DESCRIPTION, MODEL_AMOUNT]
    new_df[MODEL_ORIGIN] = 'AmericanExpress'
    
    return new_df

def main(name):

    n = len(sys.argv)
    if(n>1):
        fileName = sys.argv[1]
    else:
        fileName = name
    df =parse(name)
    print(df)
def parse(name=""):
    """
    Parses the given file by converting it, populating data from the worksheet,
    and optionally removing the temporary file.
    """
    ws, file_name = convertFile(name)
    data = populateData(ws)

    # Optional: Remove the temporary file if it exists
    try:
        if os.path.exists(file_name):
            os.remove(file_name)
    except Exception as e:
        print(f"Warning: Could not delete temp file '{file_name}': {e}")

    return data


if __name__ == "__main__":
     main(DATA_DIR+"/Summary.xls")