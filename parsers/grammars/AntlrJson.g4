grammar AntlrJson;
document: value EOF;
value: obj | arr | STRING | NUMBER | 'true' | 'false' | 'null';
obj: '{' (pair (',' pair)*)? '}';
arr: '[' (value (',' value)*)? ']';
pair: STRING ':' value;
STRING: '"' (~["\\] | '\\' .)* '"';
NUMBER: '-'? [0-9]+ ('.' [0-9]+)? ([eE] [+\-]? [0-9]+)?;
WS: [ \t\r\n]+ -> skip;
