pipeline {
    agent any

    environment {
        // Define your Docker Hub registry repository name here.
        // Replace 'yourusername' with your actual Docker Hub account username.
        DOCKER_IMAGE = 'yourusername/bug-classification'
        
        // Jenkins credentials ID configured as a "Username with password"
        DOCKER_CREDENTIALS_ID = 'docker-hub-credentials'
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out source code from Git repository...'
                checkout scm
            }
        }

        stage('Install Python Dependencies') {
            steps {
                echo 'Installing python dependencies from requirements.txt...'
                // Install requirements in the agent's environment
                sh 'pip install -r requirements.txt'
            }
        }

        stage('Verify Project') {
            steps {
                echo 'Running verify_setup.py checks...'
                // Execute the verification script to run predictions and verify dataset/model file availability
                sh 'python verify_setup.py'
            }
        }

        stage('Build Docker Image') {
            steps {
                echo "Building Docker image: ${DOCKER_IMAGE}..."
                // Build the docker image and assign the tags
                sh "docker build -t ${DOCKER_IMAGE}:latest -t ${DOCKER_IMAGE}:${env.BUILD_NUMBER} ."
            }
        }

        stage('Push Image to Docker Hub') {
            steps {
                echo 'Logging into Docker Hub and pushing image tags...'
                // Use Jenkins credential wrapping for secure authentication
                withCredentials([usernamePassword(credentialsId: env.DOCKER_CREDENTIALS_ID, 
                                                 usernameVariable: 'DOCKER_USER', 
                                                 passwordVariable: 'DOCKER_PASS')]) {
                    sh 'echo "${DOCKER_PASS}" | docker login -u "${DOCKER_USER}" --password-stdin'
                    sh "docker push ${DOCKER_IMAGE}:latest"
                    sh "docker push ${DOCKER_IMAGE}:${env.BUILD_NUMBER}"
                }
            }
        }
    }

    post {
        success {
            echo "--------------------------------------------------"
            echo "  CI/CD Build #${env.BUILD_NUMBER} COMPLETED SUCCESSFULLY!"
            echo "--------------------------------------------------"
        }
        failure {
            echo "--------------------------------------------------"
            echo "  CI/CD Build #${env.BUILD_NUMBER} FAILED!"
            echo "--------------------------------------------------"
        }
        always {
            echo 'Performing workspace clean up...'
            // Clean workspace files to free up disk space on the agent
            cleanWs()
        }
    }
}
