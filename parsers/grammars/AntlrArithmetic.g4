grammar AntlrArithmetic;
document: expr EOF;
expr: term (ADDOP term)*;
term: INT (MULOP INT)*;
ADDOP: [+\-];
MULOP: [*/];
INT: [0-9]+;
WS: [ \t\r\n]+ -> skip;
