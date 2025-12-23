# LeekScript Language Reference

## Language Characteristics
LeekScript is an imperative, functional, object-oriented and lowly typed language inspired by JavaScript, PHP and Java. In Leek Wars, it is executed on the server to generate the fights. Each instruction consumes operations and the limit is set to 20 million operations per fight round.

## Variables
```javascript
var a = 12 // local variable
global b = 'hello' // persistent global between rounds
```

## Conditions and Loops
```javascript
if (a > 12 and a < 20) {
    for (var i = 0; i < 10; ++i) { ... }
} else if (a !== null)
    while (a > 0) { a-- }
```

## Arrays
```javascript
var a = [1, 2, 3, 4]
a[2] = 10
var b = [ [1], [2], [3] ] // two dimensions
for (var value in a) { ... }
for (var index : var value in a) { ... }

// Main functions: count, push, pop, insert, inArray, arrayMap, sort etc.
```

## Associative Arrays
```javascript
var a = [ 'cle1': true, 'cle2': false ]
a['cle3'] = 100
removeKey(a, 'cle1')
for (var cle : var value in a) { ... }
```

## Functions
```javascript
function computeDamage(weapon, strength, target) { // Function with name
    return getDamage(weapon) * strength - getAbsoluteShield(target)
}
arrayMap([1, 2, 3], function(v) { // Anonymous function
    return v ** 2
})
```

## Classes
```javascript
class Cell {
    private static SIZE = 17 // static field
    public x // field
    public y
    constructor(x, y) { ... } // constructor
    distance(cell) { ... } // method
}
var cell = new Cell(5, -7)
cell.distance(my_cell)
```

## Debugging
```javascript
debug("Value of my variable = " + myVariable) // Display in personal logs
pause() // Pause the fight
setRegister('data', myData) // Save data between fights
```

## Multiple Files
```javascript
include('other.leek')
include('../folder/functions.leek')
```