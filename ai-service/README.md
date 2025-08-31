```bash
conda create -n aid-chatbot-ai python=3.11
conda init bash

# 필요시
echo '. "E:/anaconda3/etc/profile.d/conda.sh"' >> ~/.bashrc
echo 'conda activate base' >> ~/.bashrc

# 환경설정
conda activate aid-chatbot-ai
conda install -c conda-forge numpy pandas scikit-learn
pip install -r requirements.txt
```