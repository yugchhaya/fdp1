function square(num) {
    return num * num;
}
function getPassengerInfo() {
    const name = prompt("Enter passenger name:");
    const age = prompt("Enter passenger age:");
    const seatNumber = prompt("Enter seat number:");
    
    return {
        name: name,
        age: age,
        seatNumber: seatNumber
    };
}