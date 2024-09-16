/*
 * By Enchanted Stew
 * https://github.com/EnchantedStew
 * Go here: https://www.google.com/search?q=google+translate+detectar+idioma
 * and then paste the script in.
 * Replace `address` with your ip address
 */
let address = "http://127.0.0.1:8000"
let username = prompt("Enter your Minecraft username please.", "")
function main_test() {

    return window.setInterval(function () {
        if (!document.getElementById("tw-mic").parentElement.parentElement.className.includes("tw-mic-on")) {
            result = document.getElementById("tw-source-text-ta").value
            if (result != "") {
                fetch(`${address}/translate?username=${username}&text=${result}`)
                console.log(result)
            }
            document.getElementById("tw-source-text-ta").value = ""
            document.getElementById("tw-mic").click()
        }
    }, 200);
}
main_test()