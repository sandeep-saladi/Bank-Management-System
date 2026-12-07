
import mysql.connector
'''
Accounts:
---------
Account no
name
phone
address
balance
created at

functionalities:
----------------
create account
depsoit
withdraw
transfer
check balance
seacrch account
view all accounts
updqate account
delele account
transaction history


transaction:
------------

transaction_id
account_no
transaction_type
amount
desciption
created_at
'''

class Database:
    def __init__(self):
        self.con = mysql.connector.connect(
            user = 'root',
            password = '1234',
            database = 'pdbc',
            host = 'localhost'
        )
        self.crsr = self.con.cursor()

    def close(self):
        self.crsr.close()
        self.con.close()

    def commit(self):
        self.con.commit()

    def rollback(self):
        self.con.rollback()

# db = Database()
# con = db.con
# crsr = db.crsr

# query = """
#             CREATE TABLE ACCOUNTS
#             (ACCOUNT_NO INT AUTO_INCREMENT PRIMARY KEY,
#             NAME VARCHAR(30) NOT NULL, PHONE VARCHAR(15) NOT NULL,
#             ADDRESS VARCHAR(255) NOT NULL, BALANCE DECIMAL(12,2)
#             DEFAULT 0.00, CREATED_AT DATETIME DEFAULT CURRENT_TIMESTAMP);
#         """
# crsr.execute(query)

# query = """
#             CREATE TABLE TRANSACTIONS
#             (TRANSACTION_ID INT AUTO_INCREMENT PRIMARY KEY,
#             ACCOUNT_NO INT NOT NULL,TRANSACTION_TYPE VARCHAR(30) NOT NULL,
#             AMOUNT DECIMAL(12,2) NOT NULL, DESCRIPTION VARCHAR(255) NOT NULL,
#             CREATED_AT DATETIME DEFAULT CURRENT_TIMESTAMP,
            
#             FOREIGN KEY(ACCOUNT_NO)
#             REFERENCES ACCOUNTS(ACCOUNT_NO)
#             ON DELETE CASCADE
#             ) AUTO_INCREMENT = 101;
#         """
# crsr.execute(query)
# db.commit()

class Bank:
    def __init__(self):
        self.db = Database()
        self.con = self.db.con
        self.crsr = self.db.crsr

    def create_account(self):
        try:
            name = input('Enter Your Name: ')
            phone = input('Enter Your Phone Number: ')
            addr = input('Enter Your Address: ')
            balance = float(input('Enter Initial Balance: '))

            query = """
                        INSERT INTO ACCOUNTS
                        (NAME,PHONE,ADDRESS,BALANCE)
                        VALUES(%s,%s,%s,%s);
                    """
            self.crsr.execute(query,(name,phone,addr,balance))

            acc_no = self.crsr.lastrowid

            query = """
                        INSERT INTO TRANSACTIONS
                        (ACCOUNT_NO,TRANSACTION_TYPE,
                        AMOUNT,DESCRIPTION)
                        VALUES(%s,%s,%s,%s);
                    """
            self.crsr.execute(query,(acc_no,'Deposit',balance,'Initial Deposit'))
            print('Account Created Successfully!')
            print('Account Number: ',acc_no)
            self.db.commit()
        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            self.db.rollback()
            print(e)

    def deposit(self):
        try:
            acc_no = int(input('Enter Account Number: '))
            amount = float(input('Enter Your Amount: '))

            if amount <= 0:
                print('Amount should be greater than zero!')
                return

            query = """
                        SELECT * FROM ACCOUNTS
                        WHERE ACCOUNT_NO = %s;
                    """
            self.crsr.execute(query,(acc_no,))
            row = self.crsr.fetchone()

            if row == None:
                print('Account Not Found!')
                return

            query = """
                        UPDATE ACCOUNTS
                        SET BALANCE = BALANCE + %s
                        WHERE ACCOUNT_NO = %s;
                    """

            self.crsr.execute(query,(amount,acc_no))

            query = """
                        INSERT INTO TRANSACTIONS
                        (ACCOUNT_NO,TRANSACTION_TYPE,
                        AMOUNT,DESCRIPTION)
                        VALUES(%s,%s,%s,%s);
                    """
            self.crsr.execute(query,(acc_no,'Deposit',amount,'Cash Credited'))
            print(f'{amount}/- is credited successfull!')
            self.db.commit()
        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            self.db.rollback()
            print(e)

    def withdraw(self):
        try:
            acc_no = int(input('Enter Your Account Number: '))
            amount = float(input('Enter Your Amount: '))

            if amount <= 0:
                print('Amount should be greater than zero!')
                return

            query = """
                        SELECT BALANCE FROM ACCOUNTS
                        WHERE ACCOUNT_NO = %s;
                    """
            self.crsr.execute(query,(acc_no,))

            row = self.crsr.fetchone()
            if row == None:
                print('Account Not Found!')
                return

            balance = row[0]

            if balance < amount:
                print('Insufficient Funds!')
                return

            query = """
                        UPDATE ACCOUNTS
                        SET BALANCE = BALANCE - %s
                        WHERE ACCOUNT_NO = %s;
                    """
            self.crsr.execute(query,(amount,acc_no))

            query = """
                        INSERT INTO TRANSACTIONS
                        (ACCOUNT_NO,TRANSACTION_TYPE,
                        AMOUNT,DESCRIPTION)
                        VALUES(%s,%s,%s,%s);
                    """
            self.crsr.execute(query,(acc_no,'Withdraw',amount,'Cash Debited'))
            print(f'{amount}/- amount is debited successfully!')
            self.db.commit()
        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            self.db.rollback()
            print(e)

    def transfer_money(self):
        try:
            sender_acc_no = int(input("Enter Sender's Account Number: "))
            receiver_acc_no = int(input("Enter Receiver's Account Number: "))
            amount = float(input('Enter Amount: '))

            if sender_acc_no == receiver_acc_no:
                print('Both sender and receiver should not be same!')
                return

            if amount <= 0:
                print('Amount should be greater than zero!')
                return

            query = """
                        SELECT BALANCE FROM ACCOUNTS
                        WHERE ACCOUNT_NO = %s;
                    """
            self.crsr.execute(query,(sender_acc_no,))

            row = self.crsr.fetchone()
            if row == None:
                print('Sender Acccount Not Found!')
                return

            balance = row[0]

            if balance < amount:
                print('Insufficient Balance!')
                return

            query = """
                        UPDATE ACCOUNTS
                        SET BALANCE = BALANCE - %s
                        WHERE ACCOUNT_NO = %s;
                    """

            self.crsr.execute(query,(amount,sender_acc_no))

            query = """
                        SELECT * FROM ACCOUNTS
                        WHERE ACCOUNT_NO = %s;
                    """
            self.crsr.execute(query,(receiver_acc_no,))
            row = self.crsr.fetchone()

            if row == None:
                print('Receiver Acccount Not Found')
                self.db.rollback()
                return

            query = """
                        UPDATE ACCOUNTS
                        SET BALANCE = BALANCE + %s
                        WHERE ACCOUNT_NO = %s;
                    """

            self.crsr.execute(query,(amount,receiver_acc_no))

            query = """
                        INSERT INTO TRANSACTIONS
                        (ACCOUNT_NO,TRANSACTION_TYPE,
                        AMOUNT,DESCRIPTION)
                        VALUES(%s,%s,%s,%s);
                    """
            self.crsr.execute(query,(sender_acc_no,'Transfer',amount,f'Transfered to {receiver_acc_no}'))
            print(f'{amount}/- Transfered Successfully!')
            self.db.commit()
        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            self.db.rollback()
            print(e)

    def update_details(self):
        try:
            acc_no = int(input('Enter your account number: '))

            query = """
                        SELECT * FROM ACCOUNTS
                        WHERE ACCOUNT_NO = %s;
                    """
            self.crsr.execute(query,(acc_no,))
            row = self.crsr.fetchone()

            if row == None:
                print('Account Not Found!')
                return

            print('\n1. To Update Name')
            print('2. To Update Phone')
            print('3. To Update Address')
            print('4. To Update All')

            choice = int(input('Enter your choice: '))

            match choice:
                case 1:
                    new_name = input('Enter New Name: ')

                    query = """
                                UPDATE ACCOUNTS
                                SET NAME = %s
                                WHERE ACCOUNT_NO = %s;
                            """
                    self.crsr.execute(query,(new_name,acc_no))
                    print('New Name Updated Successfully!')
                    self.db.commit()
                case 2:
                    new_phone = input('Enter New Phone Number: ')

                    query = """
                                UPDATE ACCOUNTS
                                SET PHONE = %s
                                WHERE ACCOUNT_NO = %s;
                            """
                    self.crsr.execute(query,(new_phone,acc_no))
                    print('New Phone Number Updated Successfully!')
                    self.db.commit()
                case 3:
                    new_addr = input('Enter New Address: ')

                    query = """
                                UPDATE ACCOUNTS
                                SET ADDRESS = %s
                                WHERE ACCOUNT_NO = %s;
                            """
                    self.crsr.execute(query,(new_addr,acc_no))
                    print('New Address Updated Successfully!')
                    self.db.commit()
                case 4:
                    new_name = input('Enter New Name: ')
                    new_phone = input('Enter New Phone Number: ')
                    new_addr = input('Enter New Address: ')

                    query = """
                                UPDATE ACCOUNTS
                                SET NAME = %s, PHONE = %s, ADDRESS = %s
                                WHERE ACCOUNT_NO = %s;
                            """
                    self.crsr.execute(query,(new_name,new_phone,new_addr,acc_no))
                    print('All Details Updated Successfully!')
                    self.db.commit()
                case _: print('Invalid choice, try again..!')
            
        except ValueError as e:
            print(e)

    def view_all_accounts(self):
        try:
            query = """
                        SELECT * FROM ACCOUNTS;
                    """

            self.crsr.execute(query)

            rows = self.crsr.fetchall()

            if len(rows) == 0:
                print('No record found!')
                return

            print('<------- All Account Details ------->')
            for row in rows:
                print('--------------------------------------')
                print('Account Number:     ',row[0])
                print('Account Holder Name:',row[1])
                print('Phone Number:       ',row[2])
                print('Address:            ',row[3])
                print('Balance:            ',row[4])
                print('Created At:         ',row[5])
            print('--------------------------------------')
        except mysql.connector.Error as e:
            print(e)

    def search_account(self):
        try:
            acc_no = int(input('Enter Account Number: '))

            query = """
                        SELECT * FROM ACCOUNTS
                        WHERE ACCOUNT_NO = %s;
                    """
            self.crsr.execute(query,(acc_no,))

            row = self.crsr.fetchone()
            if row == None:
                print('Account Not Found!')
                return

            print('<------- Account Details ------->')
            print('--------------------------------------')
            print('Account Holder Name:',row[1])
            print('Phone Number:       ',row[2])
            print('Address:            ',row[3])
            print('Balance:            ',row[4])
            print('Created At:         ',row[5])
            print('--------------------------------------')
        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            print(e)        

    def delete_account(self):

        try:
            acc_no = int(input("Enter Account Number: "))

            query = """
                        select balance from accounts
                        where account_no = %s;
                    """
            self.crsr.execute(query, (acc_no,))
            row = self.crsr.fetchone()

            if row == None:
                print("User Doesn't Exists!")
                return

            if row[0] != 0:
                print("Amount should transfer first!")
                return

            query = """
                        DELETE FROM ACCOUNTS
                        WHERE ACCOUNT_NO = %s;
                    """
            self.crsr.execute(query, (acc_no,))
            print("Account Deleted Successfull!")
        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            print(e)

    def check_balance(self):
        try:
            acc_no = int(input("Enter Your Account number: "))

            query = """
                        select name, balance 
                        from accounts 
                        where account_no = %s;
                    """
            self.crsr.execute(query, (acc_no,))
            row = self.crsr.fetchone()

            if row == None:
                print("User Doesn't Exists!")
                return

            print("---------------------")
            print("Accountent Name: ", row[0])
            print("Available Balance: ", row[1])
            print("--------------------")

        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            print(e)

    def transaction_history(self):
        try:
            acc_no = int(input("Enter Account number: "))

            query = """
                        select * from accounts
                        where account_no = %s;
                    """
            self.crsr.execute(query,(acc_no,))
            row = self.crsr.fetchone()

            if row == None:
                print("User Doesn't Exists!")
                return

            query = """
                        select * from transactions
                        where account_no = %s
                        order by transaction_id desc;
                    """
            self.crsr.execute(query, (acc_no,))
            rows = self.crsr.fetchall()

            print("<----Transaction History---->")
            for row in rows:
                print("--------------------------")
                print("Account Number    :",row[0])
                print("Name              :",row[1])
                print("Transaction Type  :",row[2])
                print("Amount            :",row[3])
                print("Description       :",row[4])
            print("----------------------------")

        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            print(e)

class BankApplication:
    def __init__(self):
        self.bank = Bank()


    def run(self):
        print("<======Welcome to My Bank========")

        while True:
            print("1. To Create Account")
            print("2. To Deposite Amount")
            print("3. To Withdraw Amount")
            print("4. To Transfer money")
            print("5. To update Details")
            print("6. To View all Accounts")
            print("7. To Search Account")
            print("8. To Delete an Account")
            print("9. To Check Balance")
            print("10. To Check the Transaction History")
            print("11. Exit")

            choice = int(input("Enter your Choice: "))

            match choice:
                case 1: self.bank.create_account()
                case 2: self.bank.deposit()
                case 3: self.bank.withdraw()
                case 4: self.bank.transfer_money()
                case 5: self.bank.update_details()
                case 6: self.bank.view_all_accounts()
                case 7: self.bank.search_account()
                case 8: self.bank.delete_account()
                case 9: self.bank.check_balance()
                case 10: self.bank.transaction_history()
                case 11: 
                    print("Visit Again!")
                    self.bank.db.close()
                    break
                case _:print("Invalid Choice!")
ba = BankApplication()
ba.run()