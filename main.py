from pathlib import Path
import json
import random
import string
class Bank:
    database='database.json' #main database
    data=[]  # temporary data

    try:
        if Path(database).exists():
            with open(database) as fs: #dump loads
                data = json.loads(fs.read())
        else:
            print("sorry we are facing some issues")
    except Exception as err:
        print(f"an error occured as {err}")
    
    @classmethod
    def __update(cls):
        with open(cls.database,'w') as fs:
            fs.write(json.dumps(cls.data))
    
    @staticmethod
    def __accountno():
        alpha=random.choices(string.ascii_letters,k=5)
        digits=random.choices(string.digits,k=4)
        id=alpha+digits
        random.shuffle(id)
        return"".join(id) #used to convert in list
    
    def createaccount(self): #instance method
        d={
            "name":input("please tell your name: "),
            "email":input("please tell your email: "),
            "phone No.":int(input("please enter your Phoneno.: ")),
            "pin":input("please tell your pin(4 digits):"),
            "Account No.":Bank.__accountno(),
            "balance":0

        }
        print(f"Please note down your account number:{d['Account No.']}")
        if len(str(d['pin']))!= 4:
            print(f"please review your pin\n your pin is only {len(str(d['pin']))} digits")
        elif len(str(d['phone No.']))!=10:
            print("please review your phone No.")
        else:
            Bank.data.append(d)
            Bank.__update()

    def deposite_money(self):
        accNo=input("Enter your account no.: ")
        pin=int(input("Enter your pin: "))
        user_data=[i for i in Bank.data if i['Account No.']==accNo and i['pin']==pin]
        print(user_data)
        if not user_data:
            print("user not found")
        else:
            amount=int(input("Enter your amount to be deposited : "))
            if amount<=0:
                print("invalid amount")
            elif amount>10000:
                print("Amount greater than 10000")
            else:
                user_data[0]['balance']+=amount
                Bank.__update()
                print("Amount credited") 

    def withdraw_money(self):
        accNo=input("Enter your account no.: ")
        pin=int(input("Enter your pin: "))
        user_data=[i for i in Bank.data if i['Account No.']==accNo and i['pin']==pin]
        if not user_data:
            print("user not found")
        else:
            amount=int(input("Enter your amount to be withdrwan : "))
            if amount<=0:
                print("invalid amount")
            elif amount>10000:
                print("Amount greater than 10000")
            else:
                if user_data[0]['balance']<amount:
                    print("insufficient balance")
                else:
                    user_data[0]['balance']-=amount
                Bank.__update()
                print("Amount Debited")

    def details(self):
        accNo=input("Enter your account no.: ")
        pin=int(input("Enter your pin: "))
        user_data=[i for i in Bank.data if i['Account No.']==accNo and i['pin']==pin]
        if not user_data:
            print("user not found")
        else:
            for i in user_data[0]:
                print(f"{i} - {user_data[0][i]}")
        
    def update_details(self):
        accNo=input("Enter your account no.:")
        pin=input("Enter your pin:")
        user_data=[i for i in Bank.data if i['Account No.']==accNo and i['pin']==pin]
        if not user_data:
            print("user not found")
        else:
            print("you cannot change account number")
            print("Now update your details and skip it if you dont't want to update")
            #name,email,phone,pin
            new_data={
                'name':input("Enter new name: "),
                'email':input("Enter your new email: "),
                'phone No.': input("Enter your new phone number: "), #taken in string because int. values last upto 6 digits 
                'pin':input("Enter your new pin:") # and changes can be made in int. values but not in string
            }
            #handle the skipped values
            for i in new_data:
                if new_data[i] == "":
                    new_data[i] = user_data[0][i]
            print(new_data)
            new_data['Account No.']=user_data[0]['Account No.']
            new_data['balance']=user_data[0]['balance']
            #we have to update new data
            for i in user_data[0]:
                if user_data[0][i]==new_data[i]:
                    continue
                else:
                    if new_data[i].isnumeric():
                        user_data[0][i]=int(new_data[i])
                    else:
                        user_data[0][i]=new_data[i]
            Bank.__update()
            print(user_data)
            print("Data Updated")
        
    def delete_account(self):
        accNo=input("Enter your account no.: ")
        pin=int(input("Enter your pin: "))
        user_data=[i for i in Bank.data if i['Account No.']==accNo and i['pin']==pin]
        if not user_data:
            print("user not found")
        else:
            for i in Bank.data:
                if i["Account No."]==accNo and i["pin"]==pin:
                    Bank.data.remove(i)
            Bank.__update()
            print("Data Deleted....")

            


user=Bank()
print('Press 1 for creating an account')
print("Press 2 to deposit money")
print("press 3 to withdraw money")
print("Press 4 for details")
print("Press 5 for updating the details")
print("Press 6 for deleting the account")
check=int(input("Tell your choice: "))
if check==1:
    user.createaccount()
if check==2:
    user.deposite_money()
if check==3:
    user.withdraw_money()
if check==4:
    user.details()
if check==5:
    user.update_details()
if check==6:
    user.delete_account()

