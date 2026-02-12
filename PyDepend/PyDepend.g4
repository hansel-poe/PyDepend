grammar PyDepend;

// parser rules

program
    : statement* EOF
    ;

statement
    : setStmt
    | augAssignStmt
    | ifStmt
    | forStmt
    | showStmt
    | resolveStmt
    | deleteStmt
    | outputStmt
    | outputTreeStmt
    ;

setStmt
    : SET name=IDENT EQUALS expr
    ;

augAssignStmt
    : name=IDENT PLUSEQUALS expr
    ;

ifStmt
    : IF cond=expr thenBlock=block (ELSE elseBlock=block)?
    ;

forStmt
    : FOR var=IDENT IN iter_=expr block
    ;

showStmt
    : SHOW expr
    ;

resolveStmt
    : RESOLVE LPAREN env=IDENT COMMA conflicts=expr (COMMA strat=STRING)? RPAREN
    ;

deleteStmt
    : DELETE LPAREN env=IDENT COMMA list_=expr RPAREN
    ;

outputStmt
    : OUTPUT LPAREN env=IDENT RPAREN
    ;

outputTreeStmt
    : OUTPUTTREE LPAREN env=IDENT RPAREN
    ;

block
    : LBRACE statement* RBRACE
    ;

// expressions

expr
    : expr PLUS expr                       # AddExpr
    | NOT expr                             # NotExpr
    | expr EQUALS expr                     # CompareExpr
    | expr AND expr                        # AndExpr
    | LPAREN expr RPAREN                   # ParenExpr
    | str_=STRING                          # StringExpr
    | var=IDENT DOT attr=IDENT             # AttrExpr
    | var=IDENT                            # VarExpr
    | listLiteral                          # ListExpr
    | envCall                              # EnvCallExpr
    | requireCall                          # RequireCallExpr
    | analyzeCall                          # AnalyzeCallExpr
    | versionCall                          # VersionCallExpr
    | hasCall                              # HasCallExpr
    ;

listLiteral
    : LBRACK (STRING (COMMA STRING)*)? RBRACK
    ;

envCall
    : ENV LPAREN PYTHON EQUALS version=(STRING | IDENT) RPAREN
    ;

requireCall
    : REQUIRE LPAREN pkg=STRING COMMA constraint=(STRING | IDENT) RPAREN
    ;

analyzeCall
    : ANALYZE LPAREN envName=IDENT RPAREN
    ;

versionCall
    : VERSION LPAREN env=IDENT COMMA pkg=STRING RPAREN
    ;

hasCall
    : HAS LPAREN env=IDENT COMMA pkg=STRING RPAREN
    ;

// tokens

SET         : 'set';
ENV         : 'env';
PYTHON      : 'python';
REQUIRE     : 'require';
ANALYZE     : 'analyze';
RESOLVE     : 'resolve';
DELETE      : 'delete';
OUTPUT      : 'output';
OUTPUTTREE  : 'outputTree';
VERSION     : 'version';
HAS         : 'has';
IF          : 'if';
ELSE        : 'else';
FOR         : 'for';
IN          : 'in';
SHOW        : 'show';
NOT         : 'not';
AND         : 'and';

PLUSEQUALS  : '+=';
PLUS        : '+';
LBRACE      : '{';
RBRACE      : '}';
LPAREN      : '(';
RPAREN      : ')';
LBRACK      : '[';
RBRACK      : ']';
EQUALS      : '=';
DOT         : '.';
COMMA       : ',';

IDENT
    : [a-zA-Z_][a-zA-Z0-9_]*
    ;

STRING
    : '"' (~["\r\n])* '"'
    ;

COMMENT
    : '#' ~[\r\n]* -> skip
    ;

WS
    : [ \t\r\n]+ -> skip
    ;
