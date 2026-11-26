const description = document.getElementById('id_product_description');

const counter = document.getElementById('counter');


function updateCounter() {
    counter.textContent = description.value.length + '/1000';
}

description.addEventListener('input', updateCounter);

updateCounter();