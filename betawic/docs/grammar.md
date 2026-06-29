# Grammar Bahasa BetawiC

## Deskripsi
BetawiC adalah bahasa pemrograman mini berbasis Bahasa Betawi/Jakarta yang mendukung:
- Deklarasi variabel
- Ekspresi aritmatika
- Percabangan (if-else)
- Perulangan (while)
- Fungsi cetak

## Keyword
| Keyword BetawiC | Arti Betawi     | Padanan       |
|-----------------|-----------------|---------------|
| `bikin`         | buat/bikin      | var / let     |
| `kalo`          | kalau           | if            |
| `kagak`         | enggak/kalau tidak | else       |
| `selame`        | selama          | while         |
| `ngomongin`     | bilang/tampilkan | print        |
| `bener`         | benar           | true          |
| `salah`         | salah           | false         |

## Grammar (BNF/EBNF)

```
program        ::= statement*

statement      ::= var_decl
                 | assign_stmt
                 | if_stmt
                 | while_stmt
                 | print_stmt

var_decl       ::= 'bikin' IDENTIFIER '=' expression ';'

assign_stmt    ::= IDENTIFIER '=' expression ';'

if_stmt        ::= 'kalo' '(' expression ')' '{' statement* '}'
                   ( 'kagak' '{' statement* '}' )?

while_stmt     ::= 'selame' '(' expression ')' '{' statement* '}'

print_stmt     ::= 'ngomongin' '(' expression ')' ';'

expression     ::= comparison

comparison     ::= addition ( ('==' | '!=' | '<' | '>' | '<=' | '>=') addition )*

addition       ::= multiplication ( ('+' | '-') multiplication )*

multiplication ::= unary ( ('*' | '/') unary )*

unary          ::= '-' unary | primary

primary        ::= NUMBER | STRING | IDENTIFIER | 'bener' | 'salah'
                 | '(' expression ')'

IDENTIFIER     ::= [a-zA-Z_][a-zA-Z0-9_]*
NUMBER         ::= [0-9]+ ('.' [0-9]+)?
STRING         ::= '"' [^"]* '"'
```

## Contoh Program BetawiC

```
// Program pertama dalam BetawiC
bikin x = 10;
bikin y = 20;
bikin total = x + y;

ngomongin(total);

kalo (total > 25) {
    ngomongin("totalnya gede banget");
} kagak {
    ngomongin("totalnya kecil nih");
}

bikin i = 0;
selame (i < 5) {
    ngomongin(i);
    i = i + 1;
}
```
