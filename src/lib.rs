use memmap2::Mmap;
use pyo3::exceptions::PyIOError;
use pyo3::prelude::*;
use rayon::prelude::*;
use std::fs::File;
use std::io::Write;

enum Storage {
    Owned(Vec<u64>),
    Mapped(Mmap),
}

impl Storage {
    #[inline]
    fn as_u64_slice(&self) -> &[u64] {
        match self {
            Storage::Owned(v) => v.as_slice(),
            Storage::Mapped(m) => {
                let ptr = m.as_ptr() as *const u64;
                let len = m.len() / std::mem::size_of::<u64>();
                unsafe { std::slice::from_raw_parts(ptr, len) }
            }
        }
    }
}

#[pyclass]
struct RustHammingIndex {
    storage: Storage,
}

#[pymethods]
impl RustHammingIndex {
    #[new]
    fn new(codes: Vec<u64>) -> Self {
        Self { storage: Storage::Owned(codes) }
    }

    fn __len__(&self) -> usize {
        self.storage.as_u64_slice().len()
    }

    fn save(&self, path: &str) -> PyResult<()> {
        // Write to a temporary file first: `path` may be the file this index is mapped from.
        let tmp = format!("{path}.tmp");
        let mut file = File::create(&tmp).map_err(|e| PyIOError::new_err(e.to_string()))?;
        let slice = self.storage.as_u64_slice();
        let bytes = unsafe {
            std::slice::from_raw_parts(slice.as_ptr() as *const u8, std::mem::size_of_val(slice))
        };
        file.write_all(bytes).map_err(|e| PyIOError::new_err(e.to_string()))?;
        drop(file);
        std::fs::rename(&tmp, path).map_err(|e| PyIOError::new_err(e.to_string()))
    }

    #[staticmethod]
    fn load_mmap(path: &str) -> PyResult<Self> {
        let file = File::open(path).map_err(|e| PyIOError::new_err(e.to_string()))?;
        let mmap = unsafe { Mmap::map(&file).map_err(|e| PyIOError::new_err(e.to_string()))? };
        if mmap.len() % std::mem::size_of::<u64>() != 0 {
            return Err(PyIOError::new_err("Corrupt index file: unaligned byte length"));
        }
        Ok(Self { storage: Storage::Mapped(mmap) })
    }

    fn query(&self, target: u64, radius: u32) -> Vec<(usize, u32)> {
        self.storage
            .as_u64_slice()
            .iter()
            .enumerate()
            .filter_map(|(idx, &code)| {
                let dist = (code ^ target).count_ones();
                if dist <= radius { Some((idx, dist)) } else { None }
            })
            .collect()
    }

    fn query_batch(&self, py: Python<'_>, targets: Vec<u64>, radius: u32) -> Vec<Vec<(usize, u32)>> {
        let slice = self.storage.as_u64_slice();
        py.detach(|| {
            targets
                .par_iter()
                .map(|&target| {
                    slice
                        .iter()
                        .enumerate()
                        .filter_map(|(idx, &code)| {
                            let dist = (code ^ target).count_ones();
                            if dist <= radius { Some((idx, dist)) } else { None }
                        })
                        .collect()
                })
                .collect()
        })
    }
}

#[pymodule]
fn _core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<RustHammingIndex>()?;
    Ok(())
}