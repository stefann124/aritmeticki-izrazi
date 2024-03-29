# OVE TRI METODE ĆE BITI POZIVANE KROZ AUTOMATSKE TESTOVE. NEMOJTE MENJATI NAZIV, PARAMETRE I POVRATNU VREDNOST.
# Dozvoljeno je implementirati dodatne, pomoćne metode, ali isključivo u okviru ovog modula.
import re

REGEX = r'(?:\d*\.\d+)|(?:\d+)|(?:[()+\-\^/*])'


class ExpressionNotStringError(Exception):
    pass


class UnknownCharacterError(Exception):
    pass


def tokenize(expression):
    """Funkcija kreira tokene na osnovu zadatog izraza.

    Postupak formiranja liste tokena koristi regularni izraz
    zadat putem REGEX varijable. Omogućeno je pronalaženje
    sledećih tipova tokena:
        - floating-point vrednosti
        - celobrojne vrednosti
        - operatori +, -, *, /, ^
        - zagrade

    Args:
        expression (string): Izraz koji se parsira.

    Returns:
        list: Lista pronađenih tokena.

    Raises:
        AssertionError: Ako izraz nije zadat kao string.
    """
    if not isinstance(expression, str):
        raise ExpressionNotStringError("Expression should be string!")

    tokens = re.findall(REGEX, expression)

    if expression.replace(" ", "") != "".join(tokens):
        raise UnknownCharacterError("Expression contains unsupported character(s).")

    return tokens


class StackError(Exception):
    pass


class DoubleNumber(Exception):
    pass


class BracketError(Exception):
    pass


class DoubleOperator(Exception):
    pass


class IncorrectLast(Exception):
    pass


class Stek(object):
    def __init__(self):
        self.stek = []

    def push(self, value):
        self.stek.append(value)

    def pop(self):
        if self.is_empty():
            raise StackError("pop nije mogo biti obavljen jer je stek prazan")

        return self.stek.pop()

    def is_empty(self):
        if not self.stek:
            return True
        else:
            return False

    def top(self):
        if self.is_empty():
            raise StackError("top nije mogo biti obavljen jer je stek prazan")
        return self.stek[len(self.stek) - 1]

    def __len__(self):
        return len(self.stek)


def infix_to_postfix(expression):
    tokenized = correct_token(expression)  # treba dodati podrsku za negativne brojeve? ocigleno? jer npr (-7)
    stek = Stek()  # i na pocetku kad je minus isto -20 + 5 !! to trebaju kao svojevrsni brojev
    lista = []  # da se tretiraju

    for el in tokenized:
        # prvo cu da pretpostavim da su svi znakovi jednake snage?
        if is_it_number(el):
            lista.append(el)
        elif el == ")":
            print()
            right_bracket(stek, lista)
        elif stek.is_empty():
            stek.push(el)
        else:
            while True:
                if stek.is_empty():
                    stek.push(el)
                    break

                current_priority = priority(el)
                top_of_stack_p = priority(stek.top())

                if current_priority <= top_of_stack_p and stek.top() != "(":
                    lista.append(stek.pop())
                else:
                    stek.push(el)
                    break  # ovo radi ok i sa zagradom, samo sta kad je desna? // rijesi gore taj slucaj

    while not stek.is_empty():
        lista.append(stek.pop())

    return lista


def right_bracket(stek, lista):
    while stek.top() != "(":
        lista.append(stek.pop())
    stek.pop()  # na kraju kad je doso do ( samo je makne


def is_it_number(token):
    operations = ["/", "*", "+", "-", "^", "(", ")", "_"]
    it_is = True

    for operation in operations:
        if token == operation:
            it_is = False

    return it_is


def is_operator(el):
    operations = ["/", "*", "+", "-", "^", "_"]
    it_is = False

    for operation in operations:
        if el == operation:
            it_is = True

    return it_is


def priority(token):
    if token == "+" or token == "-":
        return 1
    elif token == "*" or token == "/":
        return 2  # ) tako da izbaci sve do (!
    # UKOLIKO ^ IMA VECI PRIORITET, TREBA DA BUDE =3 ZAJEDNO SA ")" JER ")" TREBA DA OCISTI
    # PRIMJER: 3^(5^7) = NA STEKU BI BIO ^(^ I O 3 5 7 I ONDA BI DOSLA ZAGRADA BA BI STAVILA UNUTRASNJI ^ PA ONDA BI
    # PAO I SPOLJASNJI UNUTRA!!!!
    elif token == "_":
        return 3
    elif token == "^" or token == ")":
        return 4
    elif token == "(":
        return 5
    else:
        return None


def check_token(expression):  # iztestirao i za sve testove radi
    raw_list = tokenize(expression)
    #  sta mi je cilj? da omogucim negativne brojeve: na pocetku, i uz pomoc zagrada ( npr (-7) tako)
    # da ne dozvolim da se dvije operacije nalaze jedna pored druge iskreno
    # dakle prvo je ste ce da provjerava, a drugo ste ce da ispravlja

    inside_brackets = 0

    # prvo provjera:
    for index in range(len(raw_list)):

        el = raw_list[index]
        if index == len(raw_list) - 1:
            if is_it_number(el) or el == ")":
                if el == ")":
                    inside_brackets = inside_brackets - 1
                break
            else:
                raise IncorrectLast("Zadnji je nepravilan")

        if el == "(":
            inside_brackets = inside_brackets + 1
            # print(index, " ovo je index i naso sam ( tu")
        elif el == ")":
            inside_brackets = inside_brackets - 1
            # print(index, " ovo je index i naso sam ) tu")

        if is_it_number(el):
            if is_it_number(raw_list[index + 1]) is True:
                raise DoubleNumber("broj pored broja u unosu ne moze!!")
        elif is_operator(el):
            if is_operator(raw_list[index + 1]):
                raise DoubleOperator("Operator jedan do drugog ne moze")

    if inside_brackets != 0:
        print(inside_brackets)
        raise BracketError("Neispravne zagrade")

    return raw_list


def correct_token(expression):
    raw_list = check_token(expression)
    corrected_list = []
    error_occured = False
    index = 0
    velicina = len(raw_list)

    try:

        while index < velicina:
            change_done = False
            if len(raw_list) < 3:
                error_occured = True  # ovo vracam ako je error ili exception
                break

            el = raw_list[index]
            if el == "-" or el == "+":
                if is_it_number(raw_list[index + 1]):
                    if index == 0:
                        new_el = el + raw_list[index + 1]
                        corrected_list.append(new_el)
                        index = index + 1  # posto je na znak, stavim na broj
                        change_done = True
                    elif raw_list[index - 1] == "(" and raw_list[index + 2] == ")":
                        new_el = el + raw_list[index + 1]
                        corrected_list.pop()  # jer ako je prosla (, a ovo treba da se desi, treba maci onda (
                        corrected_list.append(new_el)
                        index = index + 2  # jednom do broja, jednom do izlazne zagrade
                        change_done = True

                #  sad ova sekcija bi trebala samo da se nosi sa onim STO JE PREOSTALO, koje cu da testiram opasno!!
                if not change_done:
                    previous_char = raw_list[index - 1]  # uvijek ce da postoji jer je slucaj sa minusom kao prvim pkrvn
                    next_char = raw_list[index + 1]
                    if (not is_it_number(previous_char) or not is_it_number(next_char)) and raw_list[index] != "+" \
                            and (previous_char == "(" or index == 0):
                        raw_list[index] = "_"  # mijenjam ga
                    if (previous_char == "(" or index == 0) and raw_list[index] == "+":
                        raw_list.pop(index)
                        velicina = velicina - 1

            if not change_done:
                corrected_list.append(raw_list[index])

            index = index + 1  # poveca se uvijek, specijalni slucajevi sebe otkupili do ovog stepena

    except:
        error_occured = True

    if error_occured:
        return raw_list
    else:
        return corrected_list
    # treba dodati i try za svaki slucaj da ne bi pucao, tjst staviti sve u jedan veliki try


def calculate_postfix(token_list):
    print()

    counter = 0
    length = len(token_list)
    index = 0  # bice za pristupanje

    while counter < length:
        current = token_list[index]
        if (is_operator(current)):
            if current != "_":
                result = operation(token_list[index - 2], token_list[index - 1], current)
                # print("resultat za odredjen index je: ", result)
                token_list[index] = str(result)  # jer su svi ostali string
                token_list.pop(index - 2)  # prvi put za prvi broj, drugi put za drugi koji ima isti indeks
                token_list.pop(index - 2)
                index = index - 2  # jer je sve imalo indeks smanjen za dva
            else:  # trebalo bi da pokrije unarni fino
                result = operation("33", token_list[index - 1], "_")
                token_list[index] = result
                token_list.pop(index - 1)
                index = index - 1
        else:
            pass
        index = index + 1
        counter = counter + 1  # indeks se smanji ali ovo ne, tako da bi trebalo da radi, ni ne treba da se smanjuje

    # na kraju ostaje samo jedan clan.
    result_real = float(token_list[0])
    return result_real


def operation(number1, number2, operation):
    number1 = float(number1)
    number2 = float(number2)
    result = "greska"
    if operation == "+":
        result = number1 + number2
    elif operation == "-":
        result = number1 - number2
    elif operation == "/":
        result = number1 / number2
    elif operation == "*":
        result = number1 * number2
    elif operation == "^":
        result = pow(number1, number2)
    elif operation == "_":
        result = -1 * number2  # ?
    else:
        result = "greska"
    return result


def calculate_infix(expression):
    token_list = infix_to_postfix(expression)
    result = calculate_postfix(token_list)
    return result



