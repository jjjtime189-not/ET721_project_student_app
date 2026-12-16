document.querySelector('#uploadForm').addEventListener('submit', 
    function(e){
        e.preventDefault()
        const fileInput = document.querySelector('#imageInput')
        const message = document.querySelector('#message')
        if(fileInput.files.length === 0){
            message.style.color = 'red'
            message.innerHTML='<b>Please select an image</b>'
            return;
        }
        const formData = new FormData()
        formData.append('image', fileInput.files[0])
        fetch('/upload', {
            method : 'POST',
            body : formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.message){
                message.innerHTML = data.message
                message.style.color = 'green'
                setTimeout(()=>{
                    location.reload()
                }, 1000)
            }
            else{
                message.innerHTML=data.error || "Upload Failed!"
                message.style.color = 'red'

            }
        })
        .catch(error =>{
            console.error('Error',error)
            message.innerHTML = "Upload Failed!"
            message.style.color = 'red'
        })
    })
    function deleteimage(id){
        fetch(`/delete/${id}`, {
            method: 'DELETE'
        })
        .then(response => response.json())
        .then(data => {
            if (data.message){
                document.querySelector(`#image-${id}`).remove()
            }
            else{
                alert(data.error || "Delete Failed!")
            }
        })
        .catch(error =>{
            console.error('Error',error)
            alert("Delete Failed!") 
        })
    }