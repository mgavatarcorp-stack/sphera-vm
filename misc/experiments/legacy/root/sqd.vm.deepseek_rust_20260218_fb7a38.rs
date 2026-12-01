//  squid_vm.rs - SquidVM Core Implementation
//  Translation: English → Rust → Mandarin (语义核心)

use sha2::{Sha256, Digest};
use serde::{Serialize, Deserialize};
use std::collections::HashMap;
use std::time::{SystemTime, UNIX_EPOCH};

// 章鱼虚拟机核心 - SquidVM Core
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SquidVM {
    ledger: Vec<SquidEntry>,
    current_tick: u64,
    current_squid: Option<String>,
    anchors: HashMap<String, SquidEntry>,  // 锚点状态 - Anchor states
}

// 状态转移 - State Transition (Tick)
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Tick {
    state_a: Vec<f32>,  // 输入状态向量 - Input state vector
    state_b: Vec<f32>,  // 响应状态向量 - Response state vector
    timestamp: u64,
    entropy: [u8; 8],
}

// 章鱼标识 - Squid Identifier
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SquidEntry {
    squid_id: String,           // SQD-v1-[hash]-[tick]-[entropy]
    prev_squid: Option<String>, // 前序章鱼 - Previous squid
    state_hash: String,         // 语义哈希 - Semantic hash
    tick: u64,                  // 逻辑计数器 - Logical counter
    timestamp: u64,             // 时间戳 - Unix timestamp
    delta_summary: String,      // 语义摘要 - Semantic summary
    signature: Option<String>,  // 可选签名 - Optional signature
    branch: Option<String>,     // 分支标识 - Branch identifier
}

impl SquidVM {
    // 新实例 - New instance with genesis seed
    pub fn new(seed: &str) -> Self {
        let mut hasher = Sha256::new();
        hasher.update(seed.as_bytes());
        let genesis_hash = format!("{:x}", hasher.finalize());
        
        let timestamp = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_secs();
        
        let genesis = SquidEntry {
            squid_id: format!("SQD-v1-{}-0000-{}", &genesis_hash[..16], &seed[2..10]),
            prev_squid: None,
            state_hash: genesis_hash,
            tick: 0,
            timestamp,
            delta_summary: "Genesis state - 原始语义场".to_string(),
            signature: Some(seed.to_string()),
            branch: None,
        };
        
        let mut vm = SquidVM {
            ledger: vec![genesis.clone()],
            current_tick: 0,
            current_squid: Some(genesis.squid_id.clone()),
            anchors: HashMap::new(),
        };
        
        // 创世即锚点 - Genesis is anchor
        vm.anchors.insert(genesis.squid_id, genesis);
        vm
    }
    
    // 状态转移函数 - State transition function (Tick)
    pub fn tick(&mut self, state_a: Vec<f32>, state_b: Vec<f32>, summary: &str) -> String {
        // 向量组合 - Combine vectors
        let combined: Vec<f32> = state_a.iter()
            .zip(state_b.iter())
            .map(|(a, b)| a + b)
            .collect();
        
        // 语义哈希 - Semantic hash
        let mut hasher = Sha256::new();
        for val in &combined {
            hasher.update(&val.to_le_bytes());
        }
        let state_hash = format!("{:x}", hasher.finalize());
        
        // 时间戳 - Timestamp
        let timestamp = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_secs();
        
        // 熵值 - Entropy
        let entropy: [u8; 8] = rand::random();
        let entropy_hex = hex::encode(entropy);
        
        self.current_tick += 1;
        let tick_num = self.current_tick;
        
        // 构建章鱼ID - Build squid ID
        let squid_id = format!(
            "SQD-v1-{}-{:04}-{}",
            &state_hash[..16],
            tick_num,
            &entropy_hex[..8]
        );
        
        let entry = SquidEntry {
            squid_id: squid_id.clone(),
            prev_squid: self.current_squid.clone(),
            state_hash,
            tick: tick_num,
            timestamp,
            delta_summary: summary.to_string(),
            signature: None,
            branch: None,
        };
        
        self.ledger.push(entry);
        self.current_squid = Some(squid_id.clone());
        
        squid_id
    }
    
    // 创建分支 - Create branch
    pub fn branch(&mut self, from_squid: &str, branch_name: &str) -> Result<String, &'static str> {
        let parent = self.ledger.iter()
            .find(|e| e.squid_id == from_squid)
            .ok_or("Squid not found")?;
        
        let mut branch_entry = parent.clone();
        branch_entry.squid_id = format!("{}-{}", parent.squid_id, branch_name);
        branch_entry.branch = Some(branch_name.to_string());
        branch_entry.tick = parent.tick + 1;
        
        self.ledger.push(branch_entry.clone());
        Ok(branch_entry.squid_id)
    }
    
    // 设置锚点 - Set anchor
    pub fn set_anchor(&mut self, squid_id: &str) -> Result<(), &'static str> {
        let entry = self.ledger.iter()
            .find(|e| e.squid_id == squid_id)
            .ok_or("Squid not found")?
            .clone();
        
        self.anchors.insert(squid_id.to_string(), entry);
        Ok(())
    }
    
    // 重水化合 - Rehydrate state
    pub fn rehydrate(&self, target_squid: &str) -> Vec<String> {
        let mut path = Vec::new();
        let mut current = target_squid;
        
        // 逆向遍历 - Traverse backwards
        while let Some(entry) = self.ledger.iter().find(|e| e.squid_id == current) {
            path.push(entry.delta_summary.clone());
            
            match &entry.prev_squid {
                Some(prev) => current = prev,
                None => break,  // 抵达创世 - Reached genesis
            }
        }
        
        path.reverse();  // 正向语义流 - Forward semantic flow
        path
    }
    
    // 压缩链 - Compress chain (Section 11)
    pub fn compress(&mut self, start_tick: u64, end_tick: u64) -> Result<String, &'static str> {
        let entries: Vec<&SquidEntry> = self.ledger.iter()
            .filter(|e| e.tick >= start_tick && e.tick <= end_tick)
            .collect();
        
        if entries.is_empty() {
            return Err("No entries in range");
        }
        
        // 合并摘要 - Merge summaries
        let merged_summary = entries.iter()
            .map(|e| e.delta_summary.clone())
            .collect::<Vec<_>>()
            .join(" → ");
        
        // 计算超级哈希 - Compute super hash
        let mut hasher = Sha256::new();
        for entry in &entries {
            hasher.update(entry.state_hash.as_bytes());
        }
        let super_hash = format!("{:x}", hasher.finalize());
        
        // 创建超级章鱼 - Create super squid
        let super_squid = SquidEntry {
            squid_id: format!("SUPER-{}-{}-{}", super_hash, start_tick, end_tick),
            prev_squid: entries.first().unwrap().prev_squid.clone(),
            state_hash: super_hash,
            tick: self.current_tick + 1,
            timestamp: SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_secs(),
            delta_summary: format!("[COMPRESSED] {}", merged_summary),
            signature: None,
            branch: None,
        };
        
        self.ledger.push(super_squid.clone());
        Ok(super_squid.squid_id)
    }
    
    // 验证链完整性 - Verify chain integrity
    pub fn verify(&self) -> bool {
        for i in 1..self.ledger.len() {
            let current = &self.ledger[i];
            let prev = &self.ledger[i - 1];
            
            // 验证哈希链接 - Verify hash linkage
            match &current.prev_squid {
                Some(prev_id) => {
                    if prev_id != &prev.squid_id {
                        return false;
                    }
                },
                None => return false,  // 非创世节点必须有前序 - Non-genesis must have prev
            }
        }
        true
    }
}

// 语义嵌入函数 - Semantic embedding (placeholder)
pub fn embed(text: &str) -> Vec<f32> {
    // 此处应有真正的嵌入模型 - Real embedding model here
    // 当前为示例哈希投影 - Current: hash projection example
    let mut hasher = Sha256::new();
    hasher.update(text.as_bytes());
    let hash = hasher.finalize();
    
    // 将哈希转换为32维向量 - Convert hash to 32-dim vector
    hash.iter()
        .map(|&b| (b as f32) / 255.0)
        .collect()
}

// 投影矩阵 - Projection matrix (simplified)
pub fn project(vec: &[f32]) -> Vec<f32> {
    // 简化版PCA投影 - Simplified PCA projection
    // 实际应用中应使用预计算矩阵 - Real impl would use precomputed matrix
    vec.iter().map(|&x| x * 0.5).collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    
    #[test]
    fn test_genesis() {
        let seed = "0x3a7b9c1d2e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c";
        let vm = SquidVM::new(seed);
        assert_eq!(vm.ledger.len(), 1);
        assert!(vm.ledger[0].squid_id.contains("SQD-v1"));
        assert_eq!(vm.ledger[0].tick, 0);
    }
    
    #[test]
    fn test_tick() {
        let seed = "test-seed";
        let mut vm = SquidVM::new(seed);
        
        let state_a = vec![0.1, 0.2, 0.3];
        let state_b = vec![0.4, 0.5, 0.6];
        
        let squid = vm.tick(state_a, state_b, "测试状态转移");
        assert!(squid.contains("SQD-v1"));
        assert_eq!(vm.ledger.len(), 2);
        assert_eq!(vm.current_tick, 1);
    }
    
    #[test]
    fn test_branch() {
        let seed = "branch-test";
        let mut vm = SquidVM::new(seed);
        
        let state_a = vec![0.1, 0.2];
        let state_b = vec![0.3, 0.4];
        
        let parent = vm.tick(state_a, state_b, "主分支");
        let branch = vm.branch(&parent, "实验分支").unwrap();
        
        assert!(branch.contains("实验分支"));
        assert_eq!(vm.ledger.len(), 3);
    }
    
    #[test]
    fn test_rehydrate() {
        let seed = "rehydrate-test";
        let mut vm = SquidVM::new(seed);
        
        let states = [
            ("第一状态", vec![0.1, 0.2]),
            ("第二状态", vec![0.3, 0.4]),
            ("第三状态", vec![0.5, 0.6]),
        ];
        
        let mut last_squid = vm.current_squid.clone().unwrap();
        for (summary, state) in &states {
            last_squid = vm.tick(state.clone(), state.clone(), summary);
        }
        
        let path = vm.rehydrate(&last_squid);
        assert_eq!(path.len(), 4);  // 包括创世 - Including genesis
        assert!(path.contains(&"第一状态".to_string()));
    }
    
    #[test]
    fn test_compress() {
        let seed = "compress-test";
        let mut vm = SquidVM::new(seed);
        
        for i in 0..5 {
            let state = vec![i as f32 / 10.0, (i+1) as f32 / 10.0];
            vm.tick(state.clone(), state, &format!("状态-{}", i));
        }
        
        let super_squid = vm.compress(1, 3).unwrap();
        assert!(super_squid.contains("SUPER"));
        assert_eq!(vm.ledger.len(), 7);  // 创世 + 5 ticks + 1 super
    }
    
    #[test]
    fn test_verify() {
        let seed = "verify-test";
        let mut vm = SquidVM::new(seed);
        
        for i in 0..3 {
            let state = vec![i as f32];
            vm.tick(state.clone(), state, "test");
        }
        
        assert!(vm.verify());
    }
}

// 导出接口 - Public interface
pub mod prelude {
    pub use super::{SquidVM, SquidEntry, Tick, embed, project};
}

// 语义核心 - Mandarin documentation
/// 章鱼虚拟机 (SquidVM)
/// 
/// 语义哈希链式状态机，用于大语言模型的持久化记忆。
/// 通过特征向量压缩和加密哈希，实现跨会话的状态重构。
/// 
/// # 核心概念
/// - Tick: A → B 状态转移
/// - Squid: 状态标识符 SQD-v1-[hash]-[tick]-[entropy]
/// - Anchor: 不可回收的锚点状态
/// - Branch: 分支状态树