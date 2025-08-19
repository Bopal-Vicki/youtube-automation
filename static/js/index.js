const { createApp } = Vue;
        
        createApp({
            data() {
                return {
                    currentPage: 1,
                    selectedChannel: '',
                    selectedType:"",
                    uploadedImage: null,
                    previewImage: null,
                    previewMusic:null,
                    contentText: "",
                    selectedTemplate: '',
                    processedImage: null,
                    outputImage:"",
                    selectedMusic: '',
                    isPlaying: false,
                    isLoading: false,
                    flashMessages: [],
                    flashMessageCounter: 0,
                    templates:[
                      { 
                        name:"Template1",
                        imageUrl:"http://165.232.190.77:8008/static/img/template1.png"
                      },
                    ],
                    musics:[
                        { 
                        name:"music1",
                        musicUrl:"http://165.232.190.77:8008/static/audio/music1.mp3"
                        }
                    ],
                    OriginalImageInfo:{},
                }
            },
            methods: {
                goToPage(page) {
                    this.currentPage = page;
                    if(this.currentPage == 1){
                        this.isPlaying = false;
                        if(this.OriginalImageInfo.file_path) this.previewImage = this.OriginalImageInfo.file_path;
                        else this.previewImage = "";
                    }else if(this.currentPage == 2){
                        this.isPlaying = false;
                        if(this.processedImage) this.previewImage = this.processedImage;
                        else if(this.selectedTemplate != ""){
                            for(template of this.templates){
                                if(this.selectedTemplate == template.name){
                                    this.previewImage = template.imageUrl
                                }
                            }
                        }else this.previewImage = "";
                    } else if(this.currentPage  ==  3){
                        this.previewImage = this.processedImage;
                    }
                },
                
                nextPage() {
                    this.isPlaying = false;
                    if((this.currentPage + 1) == 2){
                        this.isPlaying = false;
                        if(this.processedImage) this.previewImage = this.processedImage;
                        else if(this.selectedTemplate != ""){
                            for(template of this.templates){
                                if(this.selectedTemplate == template.name){
                                    this.previewImage = template.imageUrl
                                }
                            }
                        }else this.previewImage = "";
                    }else if((this.currentPage + 1) == 3){
                        this.previewImage = this.processedImage;
                    }
                    
                    if (this.currentPage < 3) {
                        this.currentPage++;
                    }
                },
                
                previousPage() {
                    this.isPlaying = false;
                    if((this.currentPage - 1) == 1){
                        if(this.OriginalImageInfo.file_path) this.previewImage = this.OriginalImageInfo.file_path;
                        else this.previewImage = "";
                    }
                    
                    if (this.currentPage > 1) {
                        this.currentPage--;
                    }
                },
                templatePreview(){
                    for(template of this.templates){
                        if(this.selectedTemplate == template.name){
                            this.previewImage = template.imageUrl
                        }
                    }
                },
                musicPreview(){
                    for(music of this.musics){
                        if(this.selectedMusic == music.name){
                            this.previewMusic = music.musicUrl
                        }
                    }
                },
                showFlashMessage(text, type = 'info', duration = 5000) {
                    const id = this.flashMessageCounter++;
                    const message = {
                        id,
                        text,
                        type
                    };
                    
                    this.flashMessages.push(message);
                    
                    // Auto remove message after duration
                    setTimeout(() => {
                        this.removeFlashMessage(id);
                    }, duration);
                },
                
                removeFlashMessage(id) {
                    const index = this.flashMessages.findIndex(msg => msg.id === id);
                    if (index > -1) {
                        this.flashMessages.splice(index, 1);
                    }
                },
                
                handleImageUpload(event) {
                    const file = event.target.files[0];
                    if (file) {
                        this.uploadedImage = file;
                    } else {
                        this.showFlashMessage('Please choose a Image correctly.', 'error');
                    }
                },
                
                async uploadImage() {
                    if (!this.selectedChannel) {
                        this.showFlashMessage('Please select a channel first.', 'error');
                        return;
                    }

                    this.isLoading = true; // Show loading indicator

                    const formData = new FormData();
                    formData.append('file', this.uploadedImage); // Key 'file' must match FastAPI parameter name

            try {
                // Adjust the URL if your backend is on a different domain/port
                const response = await fetch('http://165.232.190.77:8008/api/v1/upload', {
                    method: 'POST',
                    body: formData, // Fetch automatically sets Content-Type to multipart/form-data
                });

                if (response.ok) { // HTTP status 200-299 indicates success
                    const data = await response.json(); // Assuming your FastAPI returns JSON on success
                    this.showFlashMessage('Image uploaded successfully!', 'success');
                    this.OriginalImageInfo = data;
                    this.previewImage = "http://165.232.190.77:8008"+data.file_path;
                } else {
                    // Handle HTTP errors (400, 413, etc. from your FastAPI)
                    const errorData = await response.json(); // FastAPI HTTPException returns JSON
                    this.showFlashMessage(`Upload failed: ${errorData.detail || response.statusText}`, 'error');
                    console.error('Upload failed:', errorData);
                }
            } catch (error) {
                // Handle network errors or other unexpected issues
                this.showFlashMessage('Network error. Could not connect to server.', 'error');
                console.error('Network error during image upload:', error);
            } finally {
                this.isLoading = false; // Hide loading indicator
            }
                },
                async processTemplate() {
                    if(this.contentText.trim() == "") return this.showFlashMessage("Add a content","info")
                    if (this.selectedTemplate && this.OriginalImageInfo) {
                        this.isLoading = true;
                        try {
                            const data = {
                                selectedTemplate : this.selectedTemplate,
                                imageInfo : this.OriginalImageInfo,
                                text : this.contentText
                            }
                            const response = await fetch('http://165.232.190.77:8008/api/v1/processtemplate', {
                                method: 'POST',
                                headers: {
                                   "Content-Type": "application/json",
                                },
                                body : JSON.stringify(data)
                            });

                            if (!response.ok) {
                                // HTTP error (e.g., 400, 422, 500)
                                const errorText = await response.text(); // For debugging non-JSON errors
                                console.error("Error response:", errorText);
                                this.showFlashMessage(errorText.status, 'error');
                            }

                            const result = await response.json();
                            if(result.status == "success"){
                            this.showFlashMessage(result.message, 'success');
                            this.outputImage = result.output_path;
                            this.processedImage = "http://165.232.190.77:8008/"+result.output_path;
                            this.previewImage = this.processedImage;
                            }

                        } catch (error) {
                            console.log(`Template processing failed: ${error.message}`);
                        } finally {
                            this.isLoading = false;
                        }
                    }
                },
                
                toggleMusic() {
                    const audio = this.$refs.audioPlayer;
                    if (!audio) return;

                    if (this.isPlaying) {
                       audio.pause();
                      this.isPlaying = !this.isPlaying;
                    } else {
                       audio.play().then(() => {
                       this.isPlaying = !this.isPlaying;
                    }).catch((e) => {
                    console.error("Playback error:", e);
                    });
                }},
                onEnded() {
                  this.isPlaying = !this.isPlaying;
                },
                async submitForm() {
                    if(this.contentText.trim() == "") return this.showFlashMessage("Add a content","warning")
                    if(this.selectedMusic == "") return this.showFlashMessage("Select a music","warning")
                    if(this.outputImage == "") return this.showFlashMessage("Process the Image First","warning")

                    const data = {
                        selectedMusic:this.selectedMusic,
                        image:this.outputImage
                    } 

                    const response = await fetch('http://techdebt.lolodating.com:5678/webhook/9b6c4bd1-61ff-4c12-bb55-a628bcc1bd4d', {
                    method: 'POST',
                    headers: {
                             "Content-Type": "application/json",
                             },
                    body: JSON.stringify(data), // Fetch automatically sets Content-Type to multipart/form-data
                    });

                if (response.ok) { // HTTP status 200-299 indicates success
                    const data = await response.json(); // Assuming your FastAPI returns JSON on success
                    this.showFlashMessage("Submitted Successfully","success")
                } else {
                    // Handle HTTP errors (400, 413, etc. from your FastAPI)
                    const errorData = await response.json(); // FastAPI HTTPException returns JSON
                    this.showFlashMessage(`submission failed: ${errorData.detail || response.statusText}`, 'error');
                    console.error('submission failed:', errorData);
                }
                },
            },
            mounted() {
                //this.addLog('Application initialized', 'success');
            }
        }).mount('#app');
