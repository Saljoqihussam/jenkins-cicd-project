// ============================================================
// Jenkinsfile - our CI/CD pipeline ("Pipeline as Code")
// ------------------------------------------------------------
// Jenkins reads this file from GitHub on every build and runs
// these stages in order:
//   1. Checkout                    -> get the latest code from GitHub
//   2. Install Dependencies & Test -> install packages, run Pytest   (CI)
//   3. Build Docker Image          -> pack the app into an image
//   4. Push to Docker Hub          -> upload the image                (CD)
//   5. Deploy to Kubernetes        -> put the new version live        (CD)
//   post                           -> print SUCCESS or FAILURE (notify)
// If any stage fails, the stages after it are skipped, so broken
// code is never deployed.
// ============================================================

pipeline {
    // Run on any available Jenkins machine (we only have one)
    agent any

    // Requirement: "a commit triggers an automated build"
    // pollSCM checks GitHub every ~2 minutes and builds only if there is a new commit.
    // If your Jenkins is reachable from the internet (e.g. via ngrok), you can replace
    // this with githubPush() and add a webhook in GitHub -> Settings -> Webhooks.
    triggers {
        pollSCM('H/2 * * * *')
    }

    // Variables used by all the stages below
    environment {
        DOCKER_IMAGE = 'hussam160803/jenkins-cicd-api'   // our image name on Docker Hub
        IMAGE_TAG    = "${BUILD_NUMBER}"                 // tag = the Jenkins build number (e.g. 12)
        K8S_DEPLOY   = 'student-api'                     // name of the Kubernetes deployment
    }

    stages {
        // STAGE 1: download the latest code from GitHub and print the commit
        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log -1 --pretty=format:"Commit: %h - %s (%an)"'
            }
        }

        // STAGE 2: install the packages and run the tests.
        // We start a fresh, temporary python:3.12-slim container so the
        // tests always run in a clean environment:
        //   --rm              delete the container when it finishes
        //   --volumes-from    give it the Jenkins workspace (our code)
        //   -w "$WORKSPACE"   work inside our code folder
        // Then: pip install the packages, and run pytest.
        // --junitxml saves the results so Jenkins can show a "Test Result" page.
        stage('Install Dependencies & Test') {
            steps {
                sh '''
                    docker run --rm \
                      --volumes-from "$HOSTNAME" \
                      -w "$WORKSPACE" \
                      python:3.12-slim \
                      sh -c "pip install --no-cache-dir --default-timeout=120 --retries=10 -r requirements.txt && python -m pytest -v --junitxml=test-results.xml"
                '''
            }
            post {
                always {
                    // Shows a "Test Result" page in Jenkins for each build
                    junit allowEmptyResults: true, testResults: 'test-results.xml'
                }
            }
        }

        // STAGE 3: build the Docker image using our Dockerfile.
        // It gets two tags: the build number (e.g. :12) and :latest.
        stage('Build Docker Image') {
            steps {
                // Tag with the build number so every build is a unique, traceable image
                sh '''
                    docker build -t ${DOCKER_IMAGE}:${IMAGE_TAG} -t ${DOCKER_IMAGE}:latest .
                '''
            }
        }

        // STAGE 4: upload the image to Docker Hub.
        // The username and password come from the Jenkins credential
        // "dockerhub-credentials", so no password is written in this file.
        // Jenkins hides the password in the logs (it shows ****).
        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-credentials',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS'
                )]) {
                    // log in, push both tags, then log out
                    sh '''
                        echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
                        docker push ${DOCKER_IMAGE}:${IMAGE_TAG}
                        docker push ${DOCKER_IMAGE}:latest
                        docker logout
                    '''
                }
            }
        }

        // STAGE 5: deploy the new image to Kubernetes.
        // The "kubeconfig" credential is the key that lets Jenkins
        // control our Kubernetes cluster.
        // Steps:
        //   1. show the kubectl version (a quick check that it works)
        //   2. sed changes ":latest" to ":<build number>" in deployment.yaml,
        //      and kubectl apply sends the result to Kubernetes
        //   3. apply the service (the localhost:30080 address)
        //   4. wait until Kubernetes has swapped the old pods for new ones
        //      (rolling update, no downtime)
        //   5. print the pods and the service
        stage('Deploy to Kubernetes') {
            steps {
                // 'kubeconfig' = a Jenkins credential of type "Secret file"
                withCredentials([file(credentialsId: 'kubeconfig', variable: 'KUBECONFIG')]) {
                    sh '''
                        kubectl version --client
                        # Replace :latest with this build's tag, then apply
                        sed "s|${DOCKER_IMAGE}:latest|${DOCKER_IMAGE}:${IMAGE_TAG}|" k8s/deployment.yaml | kubectl apply -f -
                        kubectl apply -f k8s/service.yaml
                        kubectl rollout status deployment/${K8S_DEPLOY} --timeout=180s
                        kubectl get pods,svc -l app=${K8S_DEPLOY} -o wide
                    '''
                }
            }
        }
    }

    // NOTIFY: runs after all the stages
    post {
        // Runs only if every stage passed
        success {
            echo "SUCCESS: ${JOB_NAME} #${BUILD_NUMBER} - tests passed, image ${DOCKER_IMAGE}:${IMAGE_TAG} pushed and deployed to Kubernetes."
            echo "Build URL: ${BUILD_URL}"
            // Bonus (needs the Mailer plugin + SMTP set in Manage Jenkins -> System):
            // mail to: 'your-group@example.com',
            //      subject: "SUCCESS: ${JOB_NAME} #${BUILD_NUMBER}",
            //      body: "Deployed ${DOCKER_IMAGE}:${IMAGE_TAG}\n${BUILD_URL}"
        }
        // Runs if any stage failed
        failure {
            echo "FAILURE: ${JOB_NAME} #${BUILD_NUMBER} failed. Check the console output: ${BUILD_URL}console"
            // mail to: 'your-group@example.com',
            //      subject: "FAILURE: ${JOB_NAME} #${BUILD_NUMBER}",
            //      body: "Pipeline failed. Logs: ${BUILD_URL}console"
        }
        // Runs every time, whatever the result
        always {
            echo 'Pipeline execution completed.'
            // Free disk space on the Jenkins host (ignore errors if already removed)
            sh 'docker image rm ${DOCKER_IMAGE}:${IMAGE_TAG} || true'
        }
    }
}
